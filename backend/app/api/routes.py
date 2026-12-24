"""REST API routes for ClipHarbor."""

from __future__ import annotations

import asyncio
import mimetypes

from fastapi import APIRouter, Request
from fastapi.responses import FileResponse

from app.config import settings
from app.errors import AppError, ErrorCode
from app.jobs.manager import job_manager
from app.models import (
    DownloadRequest,
    HealthResponse,
    InfoRequest,
    JobResponse,
    VideoInfoResponse,
)
from app.security.filename import build_content_disposition
from app.security.rate_limit import RateLimiter
from app.security.url_validator import is_valid_job_id, validate_url_safe
from app.services.media_tools import get_deno_status, get_ffmpeg_status
from app.services.ytdlp_service import get_ytdlp_version, ytdlp_service

router = APIRouter(prefix="/api")

info_limiter = RateLimiter(settings.info_rate_limit_per_min, window_seconds=60)
download_limiter = RateLimiter(settings.download_rate_limit_per_min, window_seconds=60)


def _client_key(request: Request) -> str:
    return request.client.host if request.client else "local"


@router.get("/health", response_model=HealthResponse)
async def health() -> HealthResponse:
    ffmpeg_ok, ffprobe_ok = get_ffmpeg_status()
    deno_ok, deno_ver, deno_meets_min = get_deno_status()
    warnings: list[str] = []
    if not ffmpeg_ok:
        warnings.append("FFmpeg is missing. HD merging and MP3 conversion require FFmpeg.")
    if not deno_ok:
        warnings.append("Deno runtime is missing. YouTube JS extraction (yt-dlp-ejs) requires Deno >= 2.3.0.")
    elif not deno_meets_min:
        warnings.append(f"Deno version {deno_ver or 'unknown'} is below recommended minimum 2.3.0.")

    status = "ok" if ffmpeg_ok else "degraded"
    return HealthResponse(
        status=status,
        app=settings.app_name,
        version=settings.app_version,
        yt_dlp_version=get_ytdlp_version(),
        ffmpeg_available=ffmpeg_ok,
        ffprobe_available=ffprobe_ok,
        deno_available=deno_ok,
        deno_version=deno_ver,
        deno_meets_min=deno_meets_min,
        active_jobs=job_manager.active_count,
        queued_jobs=job_manager.queued_count,
        concurrent_fragments=settings.concurrent_fragments,
        max_concurrent_jobs=settings.max_concurrent_jobs,
        file_ttl_seconds=settings.file_ttl_seconds,
        cache_entries=ytdlp_service.cache_size,
        warnings=warnings,
    )


@router.post("/info", response_model=VideoInfoResponse)
async def get_video_info(payload: InfoRequest, request: Request) -> VideoInfoResponse:
    info_limiter.check(_client_key(request))
    safe_url, platform = await validate_url_safe(payload.url)

    try:
        extraction = await asyncio.wait_for(
            asyncio.to_thread(ytdlp_service.extract_info, safe_url, platform),
            timeout=settings.extract_timeout_seconds,
        )
    except asyncio.TimeoutError as exc:
        raise AppError(ErrorCode.TIMEOUT) from exc

    return extraction.response


@router.post("/download", response_model=JobResponse)
async def start_download(payload: DownloadRequest, request: Request) -> JobResponse:
    download_limiter.check(_client_key(request))
    safe_url, platform = await validate_url_safe(payload.url)

    try:
        extraction = await asyncio.wait_for(
            asyncio.to_thread(ytdlp_service.extract_info, safe_url, platform),
            timeout=settings.extract_timeout_seconds,
        )
    except asyncio.TimeoutError as exc:
        raise AppError(ErrorCode.TIMEOUT) from exc

    fmt = extraction.formats_by_id.get(payload.format_id)
    if fmt is None:
        raise AppError(ErrorCode.FORMAT_NOT_FOUND)

    record = job_manager.create_job(
        url=safe_url,
        canonical_url=extraction.response.canonical_url,
        platform=platform,
        fmt=fmt,
        title=extraction.response.title,
        thumbnail_url=extraction.response.thumbnail_url,
        extract_ms=extraction.response.extract_ms,
    )
    return record.to_response()


@router.get("/jobs/{job_id}", response_model=JobResponse)
async def get_job(job_id: str) -> JobResponse:
    if not is_valid_job_id(job_id):
        raise AppError(ErrorCode.JOB_NOT_FOUND)
    return job_manager.get_job(job_id).to_response()


@router.delete("/jobs/{job_id}", response_model=JobResponse)
async def cancel_job(job_id: str) -> JobResponse:
    if not is_valid_job_id(job_id):
        raise AppError(ErrorCode.JOB_NOT_FOUND)
    return job_manager.cancel_job(job_id).to_response()


@router.get("/files/{job_id}")
async def download_file(job_id: str) -> FileResponse:
    if not is_valid_job_id(job_id):
        raise AppError(ErrorCode.JOB_NOT_FOUND)
    file_path, safe_filename = job_manager.get_file_for_job(job_id)
    media_type, _ = mimetypes.guess_type(safe_filename)
    return FileResponse(
        path=file_path,
        media_type=media_type or "application/octet-stream",
        headers={
            "Content-Disposition": build_content_disposition(safe_filename),
            "X-Content-Type-Options": "nosniff",
            "Cache-Control": "no-store",
        },
    )
