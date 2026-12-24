"""yt-dlp wrapper using the Python API directly (no shell, no cookies, no DRM)."""

from __future__ import annotations

import copy
import logging
import os
import threading
import time
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Callable

import yt_dlp
from yt_dlp.utils import DownloadError, ExtractorError

from app.adapters.registry import get_adapter
from app.config import settings
from app.errors import AppError, ErrorCode
from app.models import FormatOption, Platform, VideoInfoResponse
from app.security.url_validator import sanitize_thumbnail_url
from app.services.cache import TTLCache
from app.services.media_tools import get_deno_status

logger = logging.getLogger("clipharbor.ytdlp")


def get_ytdlp_version() -> str | None:
    return getattr(yt_dlp.version, "__version__", None)


def map_ytdlp_error(exc: Exception) -> AppError:
    """Classify yt-dlp errors into clear, specific user-facing ErrorCodes."""
    raw = str(exc)
    low = raw.lower()

    if "drm" in low or "widevine" in low or "fairplay" in low or "encrypted" in low:
        return AppError(ErrorCode.DRM_PROTECTED)
    if "private video" in low or "is private" in low or "members-only" in low or "subscribers only" in low:
        return AppError(ErrorCode.PRIVATE_CONTENT)
    if (
        "sign in to confirm" in low
        or "login required" in low
        or "log in" in low
        or "cookies" in low
        or "requested content is not available, rate-limit reached or login required" in low
        or "only available for registered users" in low
        or "confirm your age" in low
        or "age-restricted" in low
    ):
        return AppError(ErrorCode.LOGIN_REQUIRED)
    if "429" in low or "too many requests" in low or "rate-limit" in low or "blocked" in low or "captcha" in low:
        return AppError(ErrorCode.BLOCKED)
    if (
        "video unavailable" in low
        or "not available" in low
        or "has been removed" in low
        or "deleted" in low
        or "404" in low
        or "does not exist" in low
        or "geo" in low
    ):
        return AppError(ErrorCode.UNAVAILABLE)
    if "ffmpeg" in low and ("not installed" in low or "not found" in low or "aborting" in low):
        return AppError(ErrorCode.FFMPEG_MISSING)
    if "timed out" in low or "timeout" in low:
        return AppError(ErrorCode.TIMEOUT)
    if (
        "unsupported url" in low
        or "no video formats found" in low
        or "unable to extract" in low
        or "signature extraction failed" in low
        or "js challenge" in low
        or "nsig extraction failed" in low
        or "challenge solver" in low
    ):
        return AppError(ErrorCode.EXTRACTOR_OUTDATED, detail=raw[:200])

    return AppError(ErrorCode.INTERNAL_ERROR, detail=raw[:200])


def _is_throttled_or_expired_link_error(exc: Exception) -> bool:
    low = str(exc).lower()
    return any(
        token in low
        for token in (
            "403",
            "410",
            "http error 403",
            "http error 410",
            "read timed out",
            "connection reset",
            "fragment",
            "unable to download video data",
        )
    )


class _CancelledError(Exception):
    pass


@dataclass
class CachedExtraction:
    response: VideoInfoResponse
    formats_by_id: dict[str, FormatOption]
    raw_info: dict[str, Any] | None = None


class YtDlpService:
    def __init__(self) -> None:
        self._cache: TTLCache[CachedExtraction] = TTLCache(
            ttl_seconds=settings.metadata_cache_ttl_seconds,
            max_entries=settings.metadata_cache_max_entries,
        )

    @property
    def cache_size(self) -> int:
        return len(self._cache)

    def clear_cache(self) -> None:
        self._cache.clear()

    def _base_opts(self, platform: Platform) -> dict[str, Any]:
        adapter = get_adapter(platform)
        opts: dict[str, Any] = {
            "quiet": True,
            "no_warnings": True,
            "no_color": True,
            "noplaylist": True,
            "extract_flat": False,
            "socket_timeout": 20,
            "retries": 3,
            "fragment_retries": 3,
            "concurrent_fragment_downloads": settings.concurrent_fragments,
            # Chunked Range downloads mitigate single-connection CDN throttling (e.g. YouTube/FB)
            "http_chunk_size": 4 * 1024 * 1024,
            "buffersize": 1024 * 1024,
            "max_filesize": settings.max_file_size_bytes,
            "restrictfilenames": False,
            "windowsfilenames": True,
            "cachedir": False,
            "ignoreerrors": False,
            # Never pass cookies or credentials
            "cookiefile": None,
            "cookiesfrombrowser": None,
            # Restrict redirect protocols inside extractor
            "allowed_extractors": ["default"],
        }

        if settings.ffmpeg_path:
            opts["ffmpeg_location"] = str(Path(settings.ffmpeg_path).parent)

        # Respect system/env CA bundle (e.g. SSL_CERT_FILE / REQUESTS_CA_BUNDLE) while
        # keeping strict TLS verification enabled. Never set nocheckcertificate.
        if os.environ.get("SSL_CERT_FILE") or os.environ.get("REQUESTS_CA_BUNDLE"):
            opts["compat_opts"] = ["no-certifi"]

        deno_available, _, deno_meets_min = get_deno_status()
        if deno_available and deno_meets_min and settings.deno_path:
            opts["js_runtimes"] = {"deno": {"path": settings.deno_path}}

        opts.update(adapter.ytdlp_extra_opts())
        return opts

    def extract_info(
        self,
        url: str,
        platform: Platform,
        *,
        force_refresh: bool = False,
    ) -> CachedExtraction:
        adapter = get_adapter(platform)
        canonical_url = adapter.normalize_url(url)

        if not force_refresh:
            cached = self._cache.get(canonical_url)
            if cached is not None:
                resp = cached.response.model_copy(update={"cached": True, "extract_ms": 0})
                return CachedExtraction(
                    response=resp,
                    formats_by_id=cached.formats_by_id,
                    raw_info=cached.raw_info,
                )

        opts = self._base_opts(platform)
        opts["skip_download"] = True

        t0 = time.perf_counter()
        try:
            with yt_dlp.YoutubeDL(opts) as ydl:
                info = ydl.extract_info(canonical_url, download=False)
        except (DownloadError, ExtractorError) as exc:
            raise map_ytdlp_error(exc) from exc
        except Exception as exc:
            raise map_ytdlp_error(exc) from exc

        extract_ms = int((time.perf_counter() - t0) * 1000)

        if not info or not isinstance(info, dict):
            raise AppError(ErrorCode.UNAVAILABLE)

        if info.get("is_live"):
            raise AppError(ErrorCode.UNAVAILABLE, "Live streams are not supported.")

        if info.get("drm") or info.get("has_drm"):
            raise AppError(ErrorCode.DRM_PROTECTED)

        duration_raw = info.get("duration")
        duration = int(duration_raw) if isinstance(duration_raw, (int, float)) and duration_raw >= 0 else None
        if duration is not None and duration > settings.max_duration_seconds:
            raise AppError(ErrorCode.TOO_LONG)

        formats, recommended_id = adapter.build_formats(info)
        if not formats:
            raise AppError(
                ErrorCode.UNAVAILABLE,
                "No downloadable non-DRM formats were found for this link.",
            )

        response = VideoInfoResponse(
            url=url,
            canonical_url=canonical_url,
            platform=platform,
            video_id=str(info["id"]) if info.get("id") else None,
            title=str(info.get("title") or "Untitled video")[:300],
            uploader=str(info.get("uploader") or info.get("channel") or "")[:120] or None,
            duration_seconds=duration,
            thumbnail_url=sanitize_thumbnail_url(info.get("thumbnail")),
            formats=formats,
            recommended_format_id=recommended_id,
            cached=False,
            extract_ms=extract_ms,
        )
        formats_by_id = {f.id: f for f in formats}
        entry = CachedExtraction(
            response=response,
            formats_by_id=formats_by_id,
            raw_info=info,
        )
        self._cache.set(canonical_url, entry)
        return entry

    def download_format(
        self,
        url: str,
        platform: Platform,
        fmt: FormatOption,
        output_dir: Path,
        cancel_event: threading.Event,
        on_progress: Callable[[dict[str, Any]], None],
        on_stage: Callable[[str], None],
    ) -> tuple[Path, int, int]:
        """Download selected format to output_dir. Returns (file_path, download_ms, postprocess_ms)."""
        if (fmt.needs_merge or fmt.audio_codec_target in ("mp3", "m4a")) and not settings.ffmpeg_path:
            raise AppError(ErrorCode.FFMPEG_MISSING)

        output_dir.mkdir(parents=True, exist_ok=True)
        outtmpl = str(output_dir / "media.%(ext)s")

        download_start = time.perf_counter()
        postprocess_start: float | None = None
        postprocess_ms = 0
        final_paths: list[Path] = []

        def progress_hook(d: dict[str, Any]) -> None:
            if cancel_event.is_set():
                raise _CancelledError()
            status = d.get("status")
            if status == "downloading":
                downloaded = int(d.get("downloaded_bytes") or 0)
                if downloaded > settings.max_file_size_bytes:
                    raise AppError(ErrorCode.TOO_LARGE)
                total = d.get("total_bytes") or d.get("total_bytes_estimate")
                total_int = int(total) if isinstance(total, (int, float)) and total > 0 else None
                percent = (downloaded / total_int * 100.0) if total_int else 0.0
                on_progress(
                    {
                        "downloaded_bytes": downloaded,
                        "total_bytes": total_int,
                        "progress_percent": round(min(percent, 99.9), 1),
                        "speed_bps": float(d["speed"]) if isinstance(d.get("speed"), (int, float)) else None,
                        "eta_seconds": int(d["eta"]) if isinstance(d.get("eta"), (int, float)) else None,
                    }
                )
            elif status == "finished":
                filename = d.get("filename")
                if filename:
                    final_paths.append(Path(filename))
                on_stage("merging")

        def postprocessor_hook(d: dict[str, Any]) -> None:
            nonlocal postprocess_start, postprocess_ms
            if cancel_event.is_set():
                raise _CancelledError()
            if d.get("status") == "started":
                postprocess_start = time.perf_counter()
                on_stage("merging")
            elif d.get("status") == "finished":
                if postprocess_start is not None:
                    postprocess_ms += int((time.perf_counter() - postprocess_start) * 1000)
                    postprocess_start = None
                info_dict = d.get("info_dict") or {}
                fp = info_dict.get("filepath")
                if fp:
                    final_paths.append(Path(fp))

        def build_opts() -> dict[str, Any]:
            opts = self._base_opts(platform)
            opts.update(
                {
                    "format": fmt.selector,
                    "outtmpl": outtmpl,
                    "overwrites": True,
                    "progress_hooks": [progress_hook],
                    "postprocessor_hooks": [postprocessor_hook],
                    "nopart": False,
                    "continuedl": True,
                }
            )

            if fmt.kind == "video" and fmt.merge_output_format:
                opts["merge_output_format"] = fmt.merge_output_format
                # Stream copy only when merging compatible formats (no needless re-encode)
                opts["postprocessor_args"] = {"merger": ["-c", "copy"]}
            elif fmt.audio_codec_target == "mp3":
                opts["postprocessors"] = [
                    {
                        "key": "FFmpegExtractAudio",
                        "preferredcodec": "mp3",
                        "preferredquality": str(fmt.audio_bitrate_kbps or 192),
                    }
                ]
            elif fmt.audio_codec_target == "m4a":
                opts["postprocessors"] = [
                    {
                        "key": "FFmpegExtractAudio",
                        "preferredcodec": "m4a",
                        "preferredquality": str(fmt.audio_bitrate_kbps or 128),
                    }
                ]
            return opts

        # Attempt download; reuse cached extracted metadata on attempt 0 to avoid double extraction!
        # If throttled / expired link occurs, re-extract fresh URL once and retry.
        last_exc: Exception | None = None
        for attempt in range(2):
            if cancel_event.is_set():
                raise AppError(ErrorCode.CANCELLED)
            try:
                on_stage("downloading")
                cached_entry = self._cache.get(url) if attempt == 0 else None
                raw_info = cached_entry.raw_info if (cached_entry and cached_entry.raw_info) else None
                with yt_dlp.YoutubeDL(build_opts()) as ydl:
                    if raw_info is not None:
                        # Avoid re-running the extractor for the exact same recently-fetched URL
                        ydl.process_ie_result(copy.deepcopy(raw_info), download=True)
                    else:
                        ydl.download([url])
                last_exc = None
                break
            except _CancelledError as exc:
                raise AppError(ErrorCode.CANCELLED) from exc
            except AppError:
                raise
            except (DownloadError, ExtractorError) as exc:
                last_exc = exc
                if attempt == 0 and _is_throttled_or_expired_link_error(exc):
                    logger.info("Retrying download after throttled/expired error: %s", str(exc)[:120])
                    on_stage("extracting")
                    self._cache.clear()
                    time.sleep(0.6)
                    continue
                raise map_ytdlp_error(exc) from exc
            except Exception as exc:
                raise map_ytdlp_error(exc) from exc

        if last_exc is not None:
            raise map_ytdlp_error(last_exc)

        total_elapsed_ms = int((time.perf_counter() - download_start) * 1000)
        download_ms = max(0, total_elapsed_ms - postprocess_ms)

        result_file = self._resolve_output_file(output_dir, fmt.container, final_paths)
        if result_file is None or not result_file.is_file():
            raise AppError(ErrorCode.INTERNAL_ERROR, "Download finished but output file was not found.")

        size = result_file.stat().st_size
        if size > settings.max_file_size_bytes:
            result_file.unlink(missing_ok=True)
            raise AppError(ErrorCode.TOO_LARGE)

        return result_file, download_ms, postprocess_ms

    @staticmethod
    def _resolve_output_file(
        output_dir: Path,
        preferred_ext: str,
        recorded_paths: list[Path],
    ) -> Path | None:
        # Check recorded postprocessor paths first (newest last)
        for p in reversed(recorded_paths):
            if p.is_file() and not p.name.endswith(".part") and p.parent.resolve() == output_dir.resolve():
                return p

        expected = output_dir / f"media.{preferred_ext}"
        if expected.is_file():
            return expected

        candidates = [
            p
            for p in output_dir.iterdir()
            if p.is_file() and not p.name.endswith((".part", ".ytdl", ".temp"))
        ]
        if not candidates:
            return None
        return max(candidates, key=lambda p: p.stat().st_size)


ytdlp_service = YtDlpService()
