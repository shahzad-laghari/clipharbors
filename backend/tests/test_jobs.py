"""Job manager tests: random IDs, download completion, cancellation, TTL cleanup."""

from __future__ import annotations

import asyncio
import threading
import time
from datetime import datetime, timedelta, timezone
from pathlib import Path

from app.errors import AppError, ErrorCode
from app.jobs.manager import JobManager
from app.models import FormatOption, JobStatus


class FakeService:
    def __init__(self, delay: float = 0.05) -> None:
        self.delay = delay

    def download_format(
        self,
        url: str,
        platform: str,
        fmt: FormatOption,
        output_dir: Path,
        cancel_event: threading.Event,
        on_progress,
        on_stage,
    ):
        output_dir.mkdir(parents=True, exist_ok=True)
        on_stage("downloading")
        steps = 5
        for i in range(1, steps + 1):
            if cancel_event.is_set():
                raise AppError(ErrorCode.CANCELLED)
            on_progress(
                {
                    "downloaded_bytes": i * 100,
                    "total_bytes": steps * 100,
                    "progress_percent": (i / steps) * 100,
                    "speed_bps": 1000.0,
                    "eta_seconds": steps - i,
                }
            )
            time.sleep(self.delay)
        out = output_dir / f"media.{fmt.container}"
        out.write_bytes(b"fake-video-bytes")
        return out, 100, 10


def _sample_fmt() -> FormatOption:
    return FormatOption(
        id="video_720p_18",
        kind="video",
        label="720p MP4 (H.264 / AAC)",
        container="mp4",
        height=720,
        vcodec="H.264",
        acodec="AAC",
        selector="18",
    )


async def test_job_completes_and_expires(tmp_path: Path) -> None:
    mgr = JobManager(FakeService(delay=0.02), temp_dir=tmp_path, max_concurrent=2, file_ttl_seconds=60)
    mgr.start()
    try:
        job = mgr.create_job(
            url="https://www.youtube.com/watch?v=abc",
            canonical_url="https://www.youtube.com/watch?v=abc",
            platform="youtube",
            fmt=_sample_fmt(),
            title="Test Video: 1",
        )
        assert len(job.id) >= 16
        assert job.task is not None
        await job.task
        assert job.status == JobStatus.READY
        assert job.progress_percent == 100.0
        assert job.filename == "Test Video 1.mp4"

        path, name = mgr.get_file_for_job(job.id)
        assert path.is_file()
        assert name == "Test Video 1.mp4"

        # Simulate TTL expiration
        job.expires_at = datetime.now(timezone.utc) - timedelta(seconds=1)
        removed = mgr.cleanup_expired()
        assert removed == 1
        assert job.status == JobStatus.EXPIRED
        assert not path.exists()
    finally:
        await mgr.stop()


async def test_duplicate_active_job_is_reused(tmp_path: Path) -> None:
    mgr = JobManager(FakeService(delay=0.1), temp_dir=tmp_path, max_concurrent=2, file_ttl_seconds=60)
    mgr.start()
    try:
        j1 = mgr.create_job(
            url="https://www.youtube.com/watch?v=dup1",
            canonical_url="https://www.youtube.com/watch?v=dup1",
            platform="youtube",
            fmt=_sample_fmt(),
            title="Dup Test",
        )
        j2 = mgr.create_job(
            url="https://www.youtube.com/watch?v=dup1",
            canonical_url="https://www.youtube.com/watch?v=dup1",
            platform="youtube",
            fmt=_sample_fmt(),
            title="Dup Test",
        )
        assert j1.id == j2.id
        if j1.task:
            await j1.task
        # Ready, non-expired job is also reused cleanly
        j3 = mgr.create_job(
            url="https://www.youtube.com/watch?v=dup1",
            canonical_url="https://www.youtube.com/watch?v=dup1",
            platform="youtube",
            fmt=_sample_fmt(),
            title="Dup Test",
        )
        assert j3.id == j1.id
    finally:
        await mgr.stop()


async def test_job_cancel_removes_temp_files(tmp_path: Path) -> None:
    mgr = JobManager(FakeService(delay=0.2), temp_dir=tmp_path, max_concurrent=1, file_ttl_seconds=60)
    mgr.start()
    try:
        job = mgr.create_job(
            url="https://www.youtube.com/watch?v=xyz",
            canonical_url="https://www.youtube.com/watch?v=xyz",
            platform="youtube",
            fmt=_sample_fmt(),
            title="Cancel Me",
        )
        mgr.cancel_job(job.id)
        if job.task:
            try:
                await job.task
            except asyncio.CancelledError:
                pass
        assert job.status == JobStatus.CANCELLED
        assert job.job_dir is not None
        assert not job.job_dir.exists()
    finally:
        await mgr.stop()
