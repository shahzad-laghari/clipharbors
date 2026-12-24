"""Structured error hierarchy for clear, user-facing API error messages."""

from __future__ import annotations

from enum import Enum


class ErrorCode(str, Enum):
    INVALID_LINK = "invalid_link"
    UNSUPPORTED_PLATFORM = "unsupported_platform"
    PRIVATE_CONTENT = "private_content"
    LOGIN_REQUIRED = "login_required"
    BLOCKED = "blocked"
    UNAVAILABLE = "unavailable"
    DRM_PROTECTED = "drm_protected"
    TOO_LARGE = "too_large"
    TOO_LONG = "too_long"
    TIMEOUT = "timeout"
    FFMPEG_MISSING = "ffmpeg_missing"
    EXTRACTOR_OUTDATED = "extractor_outdated"
    RATE_LIMITED = "rate_limited"
    QUEUE_FULL = "queue_full"
    JOB_NOT_FOUND = "job_not_found"
    FILE_NOT_READY = "file_not_ready"
    FILE_EXPIRED = "file_expired"
    FORMAT_NOT_FOUND = "format_not_found"
    CANCELLED = "cancelled"
    INTERNAL_ERROR = "internal_error"


DEFAULT_MESSAGES: dict[ErrorCode, str] = {
    ErrorCode.INVALID_LINK: "Please enter a valid HTTPS link from YouTube, TikTok, Instagram, or Facebook.",
    ErrorCode.UNSUPPORTED_PLATFORM: "This link is not from a supported platform (YouTube, TikTok, Instagram, or Facebook).",
    ErrorCode.PRIVATE_CONTENT: "This video is private and cannot be downloaded without access.",
    ErrorCode.LOGIN_REQUIRED: "This platform requires login to view this video. ClipHarbor does not use accounts or cookies.",
    ErrorCode.BLOCKED: "Access to this video was blocked or rate-limited by the platform.",
    ErrorCode.UNAVAILABLE: "This video is unavailable, deleted, or restricted in your region.",
    ErrorCode.DRM_PROTECTED: "This content is DRM-protected and cannot be downloaded.",
    ErrorCode.TOO_LARGE: "This file exceeds the maximum allowed size limit (2 GB).",
    ErrorCode.TOO_LONG: "This video exceeds the maximum allowed duration (3 hours).",
    ErrorCode.TIMEOUT: "The request timed out. Please check your connection and try again.",
    ErrorCode.FFMPEG_MISSING: "FFmpeg is missing on this PC. Please run setup.bat or install an official FFmpeg build.",
    ErrorCode.EXTRACTOR_OUTDATED: "The video extractor may be outdated. Please run update.bat to update yt-dlp.",
    ErrorCode.RATE_LIMITED: "Too many requests. Please wait a moment before trying again.",
    ErrorCode.QUEUE_FULL: "The download queue is full. Please wait for current downloads to finish.",
    ErrorCode.JOB_NOT_FOUND: "Download job was not found or has expired.",
    ErrorCode.FILE_NOT_READY: "This download is not finished yet.",
    ErrorCode.FILE_EXPIRED: "This temporary file has expired and was removed automatically.",
    ErrorCode.FORMAT_NOT_FOUND: "The requested quality option is no longer available for this video.",
    ErrorCode.CANCELLED: "The download was cancelled.",
    ErrorCode.INTERNAL_ERROR: "An unexpected error occurred while processing this request.",
}

HTTP_STATUS_BY_CODE: dict[ErrorCode, int] = {
    ErrorCode.INVALID_LINK: 400,
    ErrorCode.UNSUPPORTED_PLATFORM: 400,
    ErrorCode.PRIVATE_CONTENT: 403,
    ErrorCode.LOGIN_REQUIRED: 403,
    ErrorCode.BLOCKED: 403,
    ErrorCode.UNAVAILABLE: 404,
    ErrorCode.DRM_PROTECTED: 403,
    ErrorCode.TOO_LARGE: 413,
    ErrorCode.TOO_LONG: 413,
    ErrorCode.TIMEOUT: 504,
    ErrorCode.FFMPEG_MISSING: 503,
    ErrorCode.EXTRACTOR_OUTDATED: 502,
    ErrorCode.RATE_LIMITED: 429,
    ErrorCode.QUEUE_FULL: 429,
    ErrorCode.JOB_NOT_FOUND: 404,
    ErrorCode.FILE_NOT_READY: 409,
    ErrorCode.FILE_EXPIRED: 410,
    ErrorCode.FORMAT_NOT_FOUND: 400,
    ErrorCode.CANCELLED: 499,
    ErrorCode.INTERNAL_ERROR: 500,
}


class AppError(Exception):
    """Structured error raised inside backend services and converted to JSON responses."""

    def __init__(
        self,
        code: ErrorCode,
        message: str | None = None,
        *,
        status_code: int | None = None,
        detail: str | None = None,
    ) -> None:
        self.code = code
        self.message = message or DEFAULT_MESSAGES[code]
        self.status_code = status_code or HTTP_STATUS_BY_CODE[code]
        self.detail = detail
        super().__init__(self.message)

    def to_payload(self) -> dict[str, object]:
        payload: dict[str, object] = {
            "error": {
                "code": self.code.value,
                "message": self.message,
            }
        }
        if self.detail:
            payload["error"]["detail"] = self.detail  # type: ignore[index]
        return payload
