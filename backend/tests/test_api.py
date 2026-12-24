"""API integration tests using FastAPI TestClient."""

from __future__ import annotations

from unittest.mock import AsyncMock, patch

from fastapi.testclient import TestClient

from app.api.routes import download_limiter, info_limiter
from app.main import create_app
from app.models import FormatOption, VideoInfoResponse
from app.services.ytdlp_service import CachedExtraction


def _mock_extraction() -> CachedExtraction:
    fmt = FormatOption(
        id="video_1080p_137",
        kind="video",
        label="1080p MP4 (H.264 / AAC)",
        container="mp4",
        height=1080,
        vcodec="H.264",
        acodec="AAC",
        filesize_bytes=12_345_678,
        needs_merge=True,
        recommended=True,
        selector="137+140",
        merge_output_format="mp4",
    )
    resp = VideoInfoResponse(
        url="https://www.youtube.com/watch?v=test123",
        canonical_url="https://www.youtube.com/watch?v=test123",
        platform="youtube",
        video_id="test123",
        title="Sample Clip",
        uploader="ClipHarbor Channel",
        duration_seconds=45,
        thumbnail_url="https://i.ytimg.com/vi/test123/hqdefault.jpg",
        formats=[fmt],
        recommended_format_id=fmt.id,
        cached=False,
        extract_ms=120,
    )
    return CachedExtraction(response=resp, formats_by_id={fmt.id: fmt})


def test_health_endpoint() -> None:
    app = create_app()
    with TestClient(app) as client:
        resp = client.get("/api/health")
        assert resp.status_code == 200
        data = resp.json()
        assert data["app"] == "ClipHarbor"
        assert "ffmpeg_available" in data
        assert "deno_available" in data
        assert resp.headers["x-content-type-options"] == "nosniff"
        assert resp.headers["x-frame-options"] == "DENY"


def test_info_rejects_private_and_invalid_urls() -> None:
    info_limiter.reset()
    app = create_app()
    with TestClient(app) as client:
        for url in ("http://127.0.0.1/video", "https://192.168.1.5/v", "https://evil.com/watch?v=1"):
            r = client.post("/api/info", json={"url": url})
            assert r.status_code == 400
            body = r.json()
            assert "error" in body
            assert body["error"]["code"] in ("invalid_link", "unsupported_platform")


def test_info_endpoint_returns_real_formats() -> None:
    info_limiter.reset()
    app = create_app()
    with (
        TestClient(app) as client,
        patch(
            "app.api.routes.validate_url_safe",
            new=AsyncMock(return_value=("https://www.youtube.com/watch?v=test123", "youtube")),
        ),
        patch("app.api.routes.ytdlp_service.extract_info", return_value=_mock_extraction()),
    ):
        r = client.post("/api/info", json={"url": "https://www.youtube.com/watch?v=test123"})
        assert r.status_code == 200
        data = r.json()
        assert data["platform"] == "youtube"
        assert data["recommended_format_id"] == "video_1080p_137"
        assert "selector" not in data["formats"][0]


def test_invalid_job_id_returns_404() -> None:
    download_limiter.reset()
    app = create_app()
    with TestClient(app) as client:
        assert client.get("/api/jobs/not-valid").status_code == 404
        assert client.delete("/api/jobs/..secret").status_code == 404
        assert client.get("/api/files/bad").status_code == 404
