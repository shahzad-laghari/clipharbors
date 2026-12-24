"""Pydantic v2 schemas for ClipHarbor API."""

from __future__ import annotations

from enum import Enum
from typing import Literal

from pydantic import BaseModel, Field

Platform = Literal["youtube", "tiktok", "instagram", "facebook"]
MediaKind = Literal["video", "audio"]


class JobStatus(str, Enum):
    QUEUED = "queued"
    EXTRACTING = "extracting"
    DOWNLOADING = "downloading"
    MERGING = "merging"
    READY = "ready"
    CANCELLED = "cancelled"
    FAILED = "failed"
    EXPIRED = "expired"


class InfoRequest(BaseModel):
    url: str = Field(..., min_length=8, max_length=2048, description="HTTPS video URL")


class FormatOption(BaseModel):
    id: str
    kind: MediaKind
    label: str
    container: str
    height: int | None = None
    width: int | None = None
    fps: float | None = None
    vcodec: str | None = None
    acodec: str | None = None
    abr_kbps: int | None = None
    filesize_bytes: int | None = None
    filesize_estimated: bool = False
    needs_merge: bool = False
    needs_reencode: bool = False
    recommended: bool = False
    selector: str = Field(..., exclude=True)
    audio_codec_target: str | None = Field(default=None, exclude=True)
    audio_bitrate_kbps: int | None = Field(default=None, exclude=True)
    merge_output_format: str | None = Field(default=None, exclude=True)


class VideoInfoResponse(BaseModel):
    url: str
    canonical_url: str
    platform: Platform
    video_id: str | None = None
    title: str
    uploader: str | None = None
    duration_seconds: int | None = None
    thumbnail_url: str | None = None
    formats: list[FormatOption]
    recommended_format_id: str | None = None
    cached: bool = False
    extract_ms: int = 0


class DownloadRequest(BaseModel):
    url: str = Field(..., min_length=8, max_length=2048)
    format_id: str = Field(..., min_length=1, max_length=64)


class JobTiming(BaseModel):
    extract_ms: int = 0
    download_ms: int = 0
    postprocess_ms: int = 0
    total_ms: int = 0


class JobResponse(BaseModel):
    id: str
    status: JobStatus
    platform: Platform
    url: str
    format_id: str
    format_label: str
    title: str | None = None
    thumbnail_url: str | None = None
    progress_percent: float = 0.0
    downloaded_bytes: int = 0
    total_bytes: int | None = None
    speed_bps: float | None = None
    eta_seconds: int | None = None
    filename: str | None = None
    file_size_bytes: int | None = None
    media_kind: MediaKind = "video"
    error_code: str | None = None
    error_message: str | None = None
    download_url: str | None = None
    expires_at: str | None = None
    created_at: str
    updated_at: str
    timing: JobTiming = Field(default_factory=JobTiming)


class HealthResponse(BaseModel):
    status: Literal["ok", "degraded"]
    app: str
    version: str
    yt_dlp_version: str | None = None
    ffmpeg_available: bool
    ffprobe_available: bool
    deno_available: bool
    deno_version: str | None = None
    deno_meets_min: bool = False
    active_jobs: int
    queued_jobs: int
    concurrent_fragments: int
    max_concurrent_jobs: int
    file_ttl_seconds: int
    cache_entries: int
    warnings: list[str] = Field(default_factory=list)
