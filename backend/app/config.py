"""Application configuration for ClipHarbor backend."""

from __future__ import annotations

import os
import shutil
import tempfile
from dataclasses import dataclass
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
LOCAL_BIN_DIR = BASE_DIR / "bin"


def _find_binary(name: str) -> str | None:
    """Locate a trusted executable in project-local bin/ or system PATH."""
    exe_name = f"{name}.exe" if os.name == "nt" else name
    local_candidate = LOCAL_BIN_DIR / exe_name
    if local_candidate.is_file():
        return str(local_candidate)
    return shutil.which(name)


@dataclass(frozen=True)
class Settings:
    app_name: str = "ClipHarbor"
    app_version: str = "1.0.0"
    host: str = os.getenv("CLIPHARBOR_HOST", "127.0.0.1")
    port: int = int(os.getenv("CLIPHARBOR_PORT", "8000"))

    # CORS origins strictly limited to local frontend dev/preview servers
    allowed_origins: tuple[str, ...] = (
        "http://127.0.0.1:5173",
        "http://localhost:5173",
        "http://127.0.0.1:4173",
        "http://localhost:4173",
    )

    # Temp storage
    temp_dir: Path = Path(
        os.getenv("CLIPHARBOR_TEMP_DIR", str(Path(tempfile.gettempdir()) / "clipharbor_jobs"))
    )
    file_ttl_seconds: int = int(os.getenv("CLIPHARBOR_FILE_TTL_SECONDS", str(15 * 60)))
    cleanup_interval_seconds: int = int(os.getenv("CLIPHARBOR_CLEANUP_INTERVAL_SECONDS", "60"))

    # Limits
    max_duration_seconds: int = int(os.getenv("CLIPHARBOR_MAX_DURATION_SECONDS", str(3 * 3600)))
    max_file_size_bytes: int = int(
        os.getenv("CLIPHARBOR_MAX_FILE_SIZE_BYTES", str(2 * 1024 * 1024 * 1024))
    )
    max_concurrent_jobs: int = max(1, min(4, int(os.getenv("CLIPHARBOR_MAX_CONCURRENT_JOBS", "3"))))
    max_queued_jobs: int = int(os.getenv("CLIPHARBOR_MAX_QUEUED_JOBS", "20"))
    extract_timeout_seconds: int = int(os.getenv("CLIPHARBOR_EXTRACT_TIMEOUT_SECONDS", "60"))
    download_timeout_seconds: int = int(os.getenv("CLIPHARBOR_DOWNLOAD_TIMEOUT_SECONDS", "600"))

    # Speed settings
    metadata_cache_ttl_seconds: int = int(os.getenv("CLIPHARBOR_CACHE_TTL_SECONDS", "120"))
    metadata_cache_max_entries: int = int(os.getenv("CLIPHARBOR_CACHE_MAX_ENTRIES", "100"))
    concurrent_fragments: int = max(
        1, min(8, int(os.getenv("CLIPHARBOR_CONCURRENT_FRAGMENTS", "8")))
    )

    # Rate limits (requests per 60s window per client IP)
    info_rate_limit_per_min: int = int(os.getenv("CLIPHARBOR_INFO_RATE_LIMIT", "20"))
    download_rate_limit_per_min: int = int(os.getenv("CLIPHARBOR_DOWNLOAD_RATE_LIMIT", "10"))

    @property
    def ffmpeg_path(self) -> str | None:
        return _find_binary("ffmpeg")

    @property
    def ffprobe_path(self) -> str | None:
        return _find_binary("ffprobe")

    @property
    def deno_path(self) -> str | None:
        return _find_binary("deno")


settings = Settings()
