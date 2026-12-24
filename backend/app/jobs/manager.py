"""In-memory asyncio job queue with bounded concurrency, cancel, retry, and TTL cleanup."""

from __future__ import annotations

import asyncio
import logging
import secrets
import shutil
import threading
import time
from dataclasses import dataclass, field
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Any

from app.config import settings
from app.errors import AppError, ErrorCode
from app.models import FormatOption, JobResponse, JobStatus, JobTiming, Platform
from app.security.filename import sanitize_filename
from app.services.ytdlp_service import YtDlpService, ytdlp_service

logger = logging.getLogger("clipharbor.jobs")


def _utcnow() -> datetime:
    return datetime.now(timezone.utc)


def _iso(dt: datetime | None) -> str | None:
    return dt.isoformat() if dt else None


@dataclass
class JobRecord:
    id: str
    url: str
    canonical_url: str
    platform: Platform
    format_id: str
    format_label: str
    media_kind: str
    status: JobStatus = JobStatus.QUEUED
    title: str | None = None
    thumbnail_url: str | None = None
    progress_percent: float = 0.0
    downloaded_bytes: int = 0
    total_bytes: int | None = None
    speed_bps: float | None = None
    eta_seconds: int | None = None
    filename: str | None = None
    file_path: Path | None = None
    file_size_bytes: int | None = None
    job_dir: Path | None = None
    error_code: str | None = None
    error_message: str | None = None
    created_at: datetime = field(default_factory=_utcnow)
    updated_at: datetime = field(default_factory=_utcnow)
    expires_at: datetime | None = None
    timing: JobTiming = field(default_factory=JobTiming)
    cancel_event: threading.Event = field(default_factory=threading.Event)
    task: asyncio.Task[None] | None = None

    def to_response(self) -> JobResponse:
        download_url = (
            f"/api/files/{self.id}"
            if self.status == JobStatus.READY and self.file_path and self.file_path.is_file()
            else None
        )
        return JobResponse(
            id=self.id,
            status=self.status,
            platform=self.platform,
            url=self.url,
            format_id=self.format_id,
            format_label=self.format_label,
            title=self.title,
            thumbnail_url=self.thumbnail_url,
            progress_percent=self.progress_percent,
            downloaded_bytes=self.downloaded_bytes,
            total_bytes=self.total_bytes,
            speed_bps=self.speed_bps,
            eta_seconds=self.eta_seconds,
            filename=self.filename,
            file_size_bytes=self.file_size_bytes,
            media_kind="audio" if self.media_kind == "audio" else "video",
            error_code=self.error_code,
            error_message=self.error_message,
            download_url=download_url,
            expires_at=_iso(self.expires_at),
            created_at=self.created_at.isoformat(),
            updated_at=self.updated_at.isoformat(),
            timing=self.timing,
        )


class JobManager:
    def __init__(
        self,
        service: YtDlpService | None = None,
        *,
        temp_dir: Path | None = None,
        max_concurrent: int | None = None,
        file_ttl_seconds: int | None = None,
    ) -> None:
        self._service = service or ytdlp_service
        self._temp_dir = temp_dir or settings.temp_dir
        self._max_concurrent = max_concurrent or settings.max_concurrent_jobs
        self._file_ttl_seconds = file_ttl_seconds or settings.file_ttl_seconds
        self._jobs: dict[str, JobRecord] = {}
        self._semaphore: asyncio.Semaphore | None = None
        self._cleanup_task: asyncio.Task[None] | None = None

    def _get_semaphore(self) -> asyncio.Semaphore:
        if self._semaphore is None:
            self._semaphore = asyncio.Semaphore(self._max_concurrent)
        return self._semaphore

    def start(self) -> None:
        self._temp_dir.mkdir(parents=True, exist_ok=True)
        # Clean stale temp directories left from an earlier crash
        self._sweep_orphan_dirs()
        self._semaphore = asyncio.Semaphore(self._max_concurrent)
        if self._cleanup_task is None or self._cleanup_task.done():
            self._cleanup_task = asyncio.create_task(self._cleanup_loop())

    async def stop(self) -> None:
        if self._cleanup_task and not self._cleanup_task.done():
            self._cleanup_task.cancel()
            try:
                await self._cleanup_task
            except asyncio.CancelledError:
                pass
        for job in list(self._jobs.values()):
            job.cancel_event.set()
            if job.task and not job.task.done():
                job.task.cancel()
        await asyncio.gather(
            *(j.task for j in self._jobs.values() if j.task is not None),
            return_exceptions=True,
        )

    def _sweep_orphan_dirs(self) -> None:
        if not self._temp_dir.exists():
            return
        active_dirs = {j.job_dir.resolve() for j in self._jobs.values() if j.job_dir}
        for child in self._temp_dir.iterdir():
            if child.is_dir() and child.resolve() not in active_dirs:
                shutil.rmtree(child, ignore_errors=True)

    @property
    def active_count(self) -> int:
        return sum(
            1
            for j in self._jobs.values()
            if j.status in (JobStatus.EXTRACTING, JobStatus.DOWNLOADING, JobStatus.MERGING)
        )

    @property
    def queued_count(self) -> int:
        return sum(1 for j in self._jobs.values() if j.status == JobStatus.QUEUED)

    def create_job(
        self,
        *,
        url: str,
        canonical_url: str,
        platform: Platform,
        fmt: FormatOption,
        title: str | None = None,
        thumbnail_url: str | None = None,
        extract_ms: int = 0,
    ) -> JobRecord:
        # Deduplicate: reuse an existing active or still-valid ready job for the exact same link + format
        now = _utcnow()
        for existing in self._jobs.values():
            if existing.canonical_url != canonical_url or existing.format_id != fmt.id:
                continue
            if existing.status in (
                JobStatus.QUEUED,
                JobStatus.EXTRACTING,
                JobStatus.DOWNLOADING,
                JobStatus.MERGING,
            ):
                return existing
            if (
                existing.status == JobStatus.READY
                and existing.file_path
                and existing.file_path.is_file()
                and (existing.expires_at is None or now < existing.expires_at)
            ):
                return existing

        in_flight = self.active_count + self.queued_count
        if in_flight >= settings.max_queued_jobs:
            raise AppError(ErrorCode.QUEUE_FULL)

        job_id = secrets.token_urlsafe(18)
        job_dir = self._temp_dir / job_id
        record = JobRecord(
            id=job_id,
            url=url,
            canonical_url=canonical_url,
            platform=platform,
            format_id=fmt.id,
            format_label=fmt.label,
            media_kind=fmt.kind,
            title=title,
            thumbnail_url=thumbnail_url,
            job_dir=job_dir,
            timing=JobTiming(extract_ms=extract_ms),
        )
        self._jobs[job_id] = record
        record.task = asyncio.create_task(self._run_job(record, fmt))
        return record

    def get_job(self, job_id: str) -> JobRecord:
        record = self._jobs.get(job_id)
        if record is None:
            raise AppError(ErrorCode.JOB_NOT_FOUND)
        return record

    def cancel_job(self, job_id: str) -> JobRecord:
        record = self.get_job(job_id)
        if record.status in (
            JobStatus.QUEUED,
            JobStatus.EXTRACTING,
            JobStatus.DOWNLOADING,
            JobStatus.MERGING,
        ):
            record.cancel_event.set()
            record.status = JobStatus.CANCELLED
            record.error_code = ErrorCode.CANCELLED.value
            record.error_message = "Download was cancelled."
            record.updated_at = _utcnow()
            if record.task and not record.task.done():
                record.task.cancel()
        self._cleanup_job_files(record)
        return record

    def get_file_for_job(self, job_id: str) -> tuple[Path, str]:
        record = self.get_job(job_id)
        if record.status == JobStatus.EXPIRED:
            raise AppError(ErrorCode.FILE_EXPIRED)
        if record.status != JobStatus.READY:
            raise AppError(ErrorCode.FILE_NOT_READY)
        if record.expires_at and _utcnow() >= record.expires_at:
            self._expire_job(record)
            raise AppError(ErrorCode.FILE_EXPIRED)
        if not record.file_path or not record.file_path.is_file():
            self._expire_job(record)
            raise AppError(ErrorCode.FILE_EXPIRED)
        return record.file_path, (record.filename or "clipharbor_video.mp4")

    async def _run_job(self, record: JobRecord, fmt: FormatOption) -> None:
        t_total_start = time.perf_counter()
        loop = asyncio.get_running_loop()

        def on_progress(data: dict[str, Any]) -> None:
            def _apply() -> None:
                if record.cancel_event.is_set() or record.status == JobStatus.CANCELLED:
                    return
                record.downloaded_bytes = int(data.get("downloaded_bytes") or 0)
                record.total_bytes = data.get("total_bytes")
                record.progress_percent = float(data.get("progress_percent") or 0.0)
                record.speed_bps = data.get("speed_bps")
                record.eta_seconds = data.get("eta_seconds")
                record.updated_at = _utcnow()

            loop.call_soon_threadsafe(_apply)

        def on_stage(stage: str) -> None:
            def _apply() -> None:
                if record.cancel_event.is_set() or record.status == JobStatus.CANCELLED:
                    return
                try:
                    record.status = JobStatus(stage)
                except ValueError:
                    return
                if stage == "merging":
                    record.progress_percent = max(record.progress_percent, 99.0)
                    record.speed_bps = None
                    record.eta_seconds = None
                record.updated_at = _utcnow()

            loop.call_soon_threadsafe(_apply)

        try:
            async with self._get_semaphore():
                if record.cancel_event.is_set():
                    record.status = JobStatus.CANCELLED
                    record.updated_at = _utcnow()
                    self._cleanup_job_files(record)
                    return

                record.status = JobStatus.DOWNLOADING
                record.updated_at = _utcnow()

                assert record.job_dir is not None
                file_path, download_ms, postprocess_ms = await asyncio.wait_for(
                    asyncio.to_thread(
                        self._service.download_format,
                        record.canonical_url,
                        record.platform,
                        fmt,
                        record.job_dir,
                        record.cancel_event,
                        on_progress,
                        on_stage,
                    ),
                    timeout=settings.download_timeout_seconds,
                )

                if record.cancel_event.is_set():
                    self._cleanup_job_files(record)
                    record.status = JobStatus.CANCELLED
                    record.updated_at = _utcnow()
                    return

                ext = file_path.suffix.lstrip(".") or fmt.container
                record.filename = sanitize_filename(record.title, ext)
                record.file_path = file_path
                record.file_size_bytes = file_path.stat().st_size
                record.progress_percent = 100.0
                record.speed_bps = None
                record.eta_seconds = None
                record.status = JobStatus.READY
                record.expires_at = _utcnow() + timedelta(seconds=self._file_ttl_seconds)
                record.timing = JobTiming(
                    extract_ms=record.timing.extract_ms,
                    download_ms=download_ms,
                    postprocess_ms=postprocess_ms,
                    total_ms=int((time.perf_counter() - t_total_start) * 1000) + record.timing.extract_ms,
                )
                record.updated_at = _utcnow()

        except asyncio.CancelledError:
            record.cancel_event.set()
            record.status = JobStatus.CANCELLED
            record.error_code = ErrorCode.CANCELLED.value
            record.error_message = "Download was cancelled."
            record.updated_at = _utcnow()
            self._cleanup_job_files(record)
        except asyncio.TimeoutError:
            record.cancel_event.set()
            record.status = JobStatus.FAILED
            record.error_code = ErrorCode.TIMEOUT.value
            record.error_message = "Download timed out. Please try again."
            record.updated_at = _utcnow()
            self._cleanup_job_files(record)
        except AppError as exc:
            record.status = JobStatus.CANCELLED if exc.code == ErrorCode.CANCELLED else JobStatus.FAILED
            record.error_code = exc.code.value
            record.error_message = exc.message
            record.updated_at = _utcnow()
            self._cleanup_job_files(record)
        except Exception as exc:
            logger.exception("Unhandled error in job %s", record.id)
            record.status = JobStatus.FAILED
            record.error_code = ErrorCode.INTERNAL_ERROR.value
            record.error_message = "An unexpected error occurred during download."
            record.updated_at = _utcnow()
            self._cleanup_job_files(record)
        finally:
            if record.status in (JobStatus.CANCELLED, JobStatus.FAILED, JobStatus.EXPIRED):
                self._cleanup_job_files(record)

    @staticmethod
    def _cleanup_job_files(record: JobRecord) -> None:
        if record.job_dir and record.job_dir.exists():
            shutil.rmtree(record.job_dir, ignore_errors=True)
        record.file_path = None

    def _expire_job(self, record: JobRecord) -> None:
        self._cleanup_job_files(record)
        record.status = JobStatus.EXPIRED
        record.updated_at = _utcnow()

    def cleanup_expired(self) -> int:
        now = _utcnow()
        removed = 0
        for job_id, record in list(self._jobs.items()):
            if record.status == JobStatus.READY and record.expires_at and now >= record.expires_at:
                self._expire_job(record)
                removed += 1
            elif record.status in (JobStatus.CANCELLED, JobStatus.FAILED, JobStatus.EXPIRED):
                # Always retry removing leftover temp dirs (Windows may release locks after thread exit)
                if record.job_dir and record.job_dir.exists() and (record.task is None or record.task.done()):
                    self._cleanup_job_files(record)
                if (now - record.updated_at).total_seconds() > self._file_ttl_seconds * 2:
                    self._cleanup_job_files(record)
                    self._jobs.pop(job_id, None)
                    removed += 1
        return removed

    async def _cleanup_loop(self) -> None:
        while True:
            try:
                await asyncio.sleep(settings.cleanup_interval_seconds)
                self.cleanup_expired()
            except asyncio.CancelledError:
                break
            except Exception:
                logger.exception("Error in cleanup loop")


job_manager = JobManager()
