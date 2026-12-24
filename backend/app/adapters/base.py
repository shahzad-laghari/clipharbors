"""Base platform adapter and real-format normalization rules."""

from __future__ import annotations

from abc import ABC, abstractmethod
from typing import Any

from app.models import FormatOption, Platform

STANDARD_HEIGHTS = (2160, 1440, 1080, 720, 480, 360)


def _friendly_vcodec(vcodec: str | None) -> str | None:
    if not vcodec or vcodec == "none":
        return None
    vc = vcodec.lower()
    if vc.startswith(("avc1", "h264")):
        return "H.264"
    if vc.startswith(("vp9", "vp09")):
        return "VP9"
    if vc.startswith(("av01", "av1")):
        return "AV1"
    if vc.startswith(("hev1", "hvc1", "hevc", "h265")):
        return "H.265"
    return vc.split(".")[0].upper()


def _friendly_acodec(acodec: str | None) -> str | None:
    if not acodec or acodec == "none":
        return None
    ac = acodec.lower()
    if ac.startswith(("mp4a", "aac")):
        return "AAC"
    if "opus" in ac:
        return "Opus"
    if "mp3" in ac:
        return "MP3"
    if "vorbis" in ac:
        return "Vorbis"
    return ac.split(".")[0].upper()


def _estimate_size(fmt: dict[str, Any], duration: float | None) -> tuple[int | None, bool]:
    exact = fmt.get("filesize")
    if isinstance(exact, (int, float)) and exact > 0:
        return int(exact), False
    approx = fmt.get("filesize_approx")
    if isinstance(approx, (int, float)) and approx > 0:
        return int(approx), True
    tbr = fmt.get("tbr")
    if isinstance(tbr, (int, float)) and tbr > 0 and isinstance(duration, (int, float)) and duration > 0:
        return int((tbr * 1000 / 8) * duration), True
    return None, False


def _is_drm_format(fmt: dict[str, Any]) -> bool:
    return bool(fmt.get("has_drm"))


def _is_h264(fmt: dict[str, Any]) -> bool:
    vc = (fmt.get("vcodec") or "").lower()
    return vc.startswith(("avc1", "h264"))


def _is_aac_m4a(fmt: dict[str, Any]) -> bool:
    ac = (fmt.get("acodec") or "").lower()
    ext = (fmt.get("ext") or "").lower()
    return ext in ("m4a", "mp4") and ac.startswith(("mp4a", "aac"))


def _is_video_stream(fmt: dict[str, Any]) -> bool:
    vc = fmt.get("vcodec")
    return bool(vc and vc != "none" and isinstance(fmt.get("height"), int) and fmt["height"] > 0)


def _is_audio_only(fmt: dict[str, Any]) -> bool:
    vc = fmt.get("vcodec")
    ac = fmt.get("acodec")
    return (vc in (None, "none")) and bool(ac and ac != "none")


def _is_progressive(fmt: dict[str, Any]) -> bool:
    vc = fmt.get("vcodec")
    ac = fmt.get("acodec")
    return bool(vc and vc != "none") and bool(ac and ac != "none")


def _sum_sizes(
    video_fmt: dict[str, Any],
    audio_fmt: dict[str, Any] | None,
    duration: float | None,
) -> tuple[int | None, bool]:
    v_size, v_est = _estimate_size(video_fmt, duration)
    if audio_fmt is None:
        return v_size, v_est
    a_size, a_est = _estimate_size(audio_fmt, duration)
    if v_size is None or a_size is None:
        return None, False
    return v_size + a_size, (v_est or a_est)


def _is_direct_https(fmt: dict[str, Any]) -> bool:
    proto = (fmt.get("protocol") or "").lower()
    return proto in ("https", "http")


def _video_rank(fmt: dict[str, Any]) -> tuple[int, int, int, int, float]:
    """Rank video formats: prefer direct HTTPS over HLS/m3u8, H.264, MP4, higher fps/bitrate."""
    direct_pref = 1 if _is_direct_https(fmt) else 0
    h264_pref = 2 if _is_h264(fmt) else 0
    mp4_pref = 1 if (fmt.get("ext") or "").lower() == "mp4" else 0
    fps = int(fmt.get("fps") or 0)
    tbr = float(fmt.get("tbr") or fmt.get("vbr") or 0.0)
    return (direct_pref, h264_pref, mp4_pref, fps, tbr)


def _audio_rank(fmt: dict[str, Any]) -> tuple[int, int, float]:
    direct_pref = 1 if _is_direct_https(fmt) else 0
    aac_pref = 1 if _is_aac_m4a(fmt) else 0
    abr = float(fmt.get("abr") or fmt.get("tbr") or 0.0)
    return (direct_pref, aac_pref, abr)


def _height_label(height: int) -> str:
    if height >= 2160:
        return "4K (2160p)"
    if height >= 1440:
        return "2K (1440p)"
    return f"{height}p"


def _display_resolution(fmt: dict[str, Any]) -> int:
    """Return industry-standard tier height (uses short side for vertical videos)."""
    h = int(fmt["height"])
    w = fmt.get("width")
    if isinstance(w, int) and w > 0 and h > w:
        return w
    return h


def _bucket_height(height: int) -> int:
    for tier in STANDARD_HEIGHTS:
        if abs(height - tier) <= 12:
            return tier
    return height


class PlatformAdapter(ABC):
    """Per-platform adapter defining extraction options and format selection."""

    platform: Platform
    display_name: str

    def ytdlp_extra_opts(self) -> dict[str, Any]:
        """Optional platform-specific yt-dlp options (no cookies or auth)."""
        return {}

    @abstractmethod
    def normalize_url(self, url: str) -> str:
        """Normalize a validated platform URL for caching and extraction."""

    def build_formats(self, info: dict[str, Any]) -> tuple[list[FormatOption], str | None]:
        """Build deduplicated, real-only FormatOption list without upscaling."""
        raw_formats: list[dict[str, Any]] = [
            f for f in (info.get("formats") or []) if isinstance(f, dict) and not _is_drm_format(f)
        ]
        duration = info.get("duration")

        # Separate real video and audio candidates
        video_streams = [f for f in raw_formats if _is_video_stream(f) and f.get("format_id")]
        audio_streams = [f for f in raw_formats if _is_audio_only(f) and f.get("format_id")]

        # Pick best audio for muxing (prefer AAC/m4a for zero-reencode MP4 stream copy)
        best_aac_audio = max(
            (a for a in audio_streams if _is_aac_m4a(a)),
            key=_audio_rank,
            default=None,
        )
        best_any_audio = max(audio_streams, key=_audio_rank, default=None)

        # Group video streams by actual resolution tier (never upscale; short side for vertical)
        by_height: dict[int, list[dict[str, Any]]] = {}
        for vf in video_streams:
            h = int(vf["height"])
            if h < 144 or h > 4000:
                continue
            tier = _display_resolution(vf)
            if tier < 144 or tier > 2200:
                continue
            bucket = _bucket_height(tier)
            by_height.setdefault(bucket, []).append(vf)

        options: list[FormatOption] = []

        for height in sorted(by_height.keys(), reverse=True):
            candidates = by_height[height]
            best_h264 = max((c for c in candidates if _is_h264(c)), key=_video_rank, default=None)
            best_overall = max(candidates, key=_video_rank)

            # Prefer H.264 when available at this resolution; otherwise use best real codec
            chosen = best_h264 if best_h264 is not None else best_overall
            fmt_id = str(chosen["format_id"])
            progressive = _is_progressive(chosen)

            # Decide matching audio stream and container
            if progressive:
                paired_audio = None
                selector = fmt_id
                vcodec_name = _friendly_vcodec(chosen.get("vcodec"))
                acodec_name = _friendly_acodec(chosen.get("acodec"))
                needs_merge = False
                container = (chosen.get("ext") or "mp4").lower()
                needs_reencode = False
                merge_out = "mp4" if container in ("mp4", "mov", "m4v") else None
                if merge_out == "mp4":
                    container = "mp4"
            else:
                # Choose AAC/M4A audio when available so FFmpeg can stream-copy into MP4
                paired_audio = best_aac_audio if (_is_h264(chosen) and best_aac_audio) else best_any_audio
                if paired_audio is not None:
                    selector = f"{fmt_id}+{paired_audio['format_id']}"
                    needs_merge = True
                    vcodec_name = _friendly_vcodec(chosen.get("vcodec"))
                    acodec_name = _friendly_acodec(paired_audio.get("acodec"))
                else:
                    selector = fmt_id
                    needs_merge = False
                    vcodec_name = _friendly_vcodec(chosen.get("vcodec"))
                    acodec_name = None

                # Stream copy into MP4 when H.264 + AAC (or compatible), else keep MKV/WebM or MP4
                if _is_h264(chosen) and (paired_audio is None or _is_aac_m4a(paired_audio)):
                    container = "mp4"
                    merge_out = "mp4"
                    needs_reencode = False
                elif (chosen.get("ext") or "").lower() == "webm" or vcodec_name in ("VP9", "AV1"):
                    container = "mp4" if _is_aac_m4a(paired_audio or {}) else "webm"
                    merge_out = "mkv" if container == "webm" and _is_aac_m4a(paired_audio or {}) else container
                    needs_reencode = False
                    if merge_out == "mkv":
                        container = "mkv"
                else:
                    container = "mp4"
                    merge_out = "mp4"
                    needs_reencode = False

            size_bytes, is_est = _sum_sizes(chosen, paired_audio, duration)
            codec_summary = " / ".join(c for c in (vcodec_name, acodec_name) if c)
            actual_w = int(chosen["width"]) if isinstance(chosen.get("width"), int) else None
            actual_h = int(chosen["height"]) if isinstance(chosen.get("height"), int) else None
            is_vertical = bool(actual_w and actual_h and actual_h > actual_w)
            label = f"{_height_label(height)}{' Vertical' if is_vertical else ''} {container.upper()}"
            if codec_summary:
                label = f"{label} ({codec_summary})"

            options.append(
                FormatOption(
                    id=f"video_{height}p_{fmt_id}",
                    kind="video",
                    label=label,
                    container=container,
                    height=actual_h or height,
                    width=actual_w,
                    fps=float(chosen["fps"]) if isinstance(chosen.get("fps"), (int, float)) else None,
                    vcodec=vcodec_name,
                    acodec=acodec_name,
                    filesize_bytes=size_bytes,
                    filesize_estimated=is_est,
                    needs_merge=needs_merge,
                    needs_reencode=needs_reencode,
                    selector=selector,
                    merge_output_format=merge_out,
                )
            )

        # Fallback: single progressive format where height wasn't reported (some FB/IG/TikTok posts)
        if not options:
            fallback_videos = [
                f
                for f in raw_formats
                if f.get("format_id") and (f.get("vcodec") != "none") and f.get("ext") in ("mp4", "webm", "mov")
            ]
            if fallback_videos:
                best = max(fallback_videos, key=_video_rank)
                fmt_id = str(best["format_id"])
                size_bytes, is_est = _estimate_size(best, duration)
                vcodec_name = _friendly_vcodec(best.get("vcodec"))
                acodec_name = _friendly_acodec(best.get("acodec"))
                container = (best.get("ext") or "mp4").lower()
                options.append(
                    FormatOption(
                        id=f"video_best_{fmt_id}",
                        kind="video",
                        label=f"Best Quality {container.upper()}",
                        container=container,
                        height=int(best["height"]) if isinstance(best.get("height"), int) else None,
                        width=int(best["width"]) if isinstance(best.get("width"), int) else None,
                        vcodec=vcodec_name,
                        acodec=acodec_name,
                        filesize_bytes=size_bytes,
                        filesize_estimated=is_est,
                        needs_merge=False,
                        needs_reencode=False,
                        selector=fmt_id,
                        merge_output_format="mp4" if container == "mp4" else None,
                    )
                )

        # Audio options: M4A (stream copy preferred) and MP3 (FFmpeg conversion)
        audio_source = best_aac_audio or best_any_audio
        if audio_source is None and video_streams:
            # Progressive video can still yield extracted audio
            audio_source = max(video_streams, key=lambda f: float(f.get("abr") or f.get("tbr") or 0.0))

        if audio_source is not None:
            m4a_source = best_aac_audio or audio_source
            m4a_size, m4a_est = _estimate_size(m4a_source, duration)
            m4a_is_native = _is_aac_m4a(m4a_source) and _is_audio_only(m4a_source)
            m4a_abr = int(m4a_source.get("abr") or 128) if m4a_source.get("abr") else None
            options.append(
                FormatOption(
                    id="audio_m4a",
                    kind="audio",
                    label=f"M4A Audio{f' ({m4a_abr} kbps)' if m4a_abr else ''} (AAC)",
                    container="m4a",
                    acodec="AAC",
                    abr_kbps=m4a_abr,
                    filesize_bytes=m4a_size if m4a_is_native else None,
                    filesize_estimated=m4a_est if m4a_is_native else False,
                    needs_merge=False,
                    needs_reencode=not m4a_is_native,
                    selector=str(m4a_source["format_id"]) if m4a_is_native else "bestaudio/best",
                    audio_codec_target="m4a",
                    audio_bitrate_kbps=m4a_abr or 128,
                )
            )

            mp3_is_native = (audio_source.get("ext") or "").lower() == "mp3" and _is_audio_only(audio_source)
            mp3_abr = int(audio_source.get("abr") or 128) if (mp3_is_native and audio_source.get("abr")) else (128 if mp3_is_native else 192)
            native_mp3_size, native_mp3_est = _estimate_size(audio_source, duration) if mp3_is_native else (None, False)
            mp3_est_size = (
                native_mp3_size
                if native_mp3_size is not None
                else (
                    int((mp3_abr * 1000 / 8) * duration)
                    if isinstance(duration, (int, float)) and duration > 0
                    else None
                )
            )
            options.append(
                FormatOption(
                    id="audio_mp3",
                    kind="audio",
                    label=f"MP3 Audio ({mp3_abr} kbps)",
                    container="mp3",
                    acodec="MP3",
                    abr_kbps=mp3_abr,
                    filesize_bytes=mp3_est_size,
                    filesize_estimated=native_mp3_est if native_mp3_size is not None else (mp3_est_size is not None),
                    needs_merge=False,
                    needs_reencode=not mp3_is_native,
                    selector=str(audio_source["format_id"]) if _is_audio_only(audio_source) else "bestaudio/best",
                    audio_codec_target=None if mp3_is_native else "mp3",
                    audio_bitrate_kbps=mp3_abr,
                )
            )

        recommended_id = self._pick_recommended(options)
        for opt in options:
            opt.recommended = opt.id == recommended_id

        return options, recommended_id

    @staticmethod
    def _pick_recommended(options: list[FormatOption]) -> str | None:
        video_opts = [o for o in options if o.kind == "video"]
        if not video_opts:
            return options[0].id if options else None

        # Next: highest video <= 1080p (by short side for vertical videos)
        def _tier(o: FormatOption) -> int:
            if o.width and o.height and o.height > o.width:
                return o.width
            return o.height or 0

        # Default: 1080p MP4 H.264/AAC when available
        for o in video_opts:
            if (1068 <= _tier(o) <= 1092) and o.container == "mp4" and o.vcodec == "H.264":
                return o.id

        # Next: any 1080p MP4
        for o in video_opts:
            if (1068 <= _tier(o) <= 1092) and o.container == "mp4":
                return o.id

        # Next: highest H.264 MP4 <= 1080p
        h264_le_1080 = [
            o for o in video_opts if o.container == "mp4" and o.vcodec == "H.264" and _tier(o) <= 1092
        ]
        if h264_le_1080:
            return max(h264_le_1080, key=_tier).id

        # Next: highest video <= 1080p
        le_1080 = [o for o in video_opts if _tier(o) <= 1092]
        if le_1080:
            return max(le_1080, key=_tier).id

        return video_opts[0].id
