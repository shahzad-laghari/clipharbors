"""Adapter tests: URL normalization, real-only formats, no-upscale, default 1080p, error mapping."""

from __future__ import annotations

import pytest

from app.adapters.registry import get_adapter
from app.errors import ErrorCode
from app.services.ytdlp_service import map_ytdlp_error


def test_youtube_url_normalization() -> None:
    yt = get_adapter("youtube")
    assert yt.normalize_url("https://youtu.be/abc123?si=xyz") == "https://www.youtube.com/watch?v=abc123"
    assert (
        yt.normalize_url("https://m.youtube.com/shorts/short99?feature=share")
        == "https://www.youtube.com/watch?v=short99"
    )
    assert (
        yt.normalize_url("https://www.youtube.com/watch?v=vid42&list=PL123&t=10s")
        == "https://www.youtube.com/watch?v=vid42"
    )


def test_real_formats_default_1080p_h264_and_no_upscale() -> None:
    yt = get_adapter("youtube")
    sample_info = {
        "duration": 120,
        "formats": [
            # Real max is 1080p — 4K/1440p must NOT be invented
            {
                "format_id": "137",
                "ext": "mp4",
                "vcodec": "avc1.640028",
                "acodec": "none",
                "height": 1080,
                "width": 1920,
                "fps": 30,
                "tbr": 4000,
                "filesize": 60_000_000,
            },
            {
                "format_id": "248",
                "ext": "webm",
                "vcodec": "vp9",
                "acodec": "none",
                "height": 1080,
                "width": 1920,
                "fps": 30,
                "tbr": 3500,
            },
            {
                "format_id": "136",
                "ext": "mp4",
                "vcodec": "avc1.4d401f",
                "acodec": "none",
                "height": 720,
                "width": 1280,
                "fps": 30,
                "filesize": 30_000_000,
            },
            {
                "format_id": "drm_999",
                "ext": "mp4",
                "vcodec": "avc1.640033",
                "acodec": "none",
                "height": 2160,
                "has_drm": True,
            },
            {
                "format_id": "140",
                "ext": "m4a",
                "vcodec": "none",
                "acodec": "mp4a.40.2",
                "abr": 128,
                "filesize": 2_000_000,
            },
        ],
    }

    formats, rec_id = yt.build_formats(sample_info)
    heights = [f.height for f in formats if f.kind == "video"]
    # Never upscale and DRM stream filtered out
    assert max(heights) == 1080
    assert 2160 not in heights

    # Default recommended is 1080p MP4 H.264/AAC
    rec = next(f for f in formats if f.id == rec_id)
    assert rec.recommended is True
    assert rec.height == 1080
    assert rec.container == "mp4"
    assert rec.vcodec == "H.264"
    assert rec.acodec == "AAC"
    assert rec.needs_merge is True
    assert rec.filesize_bytes == 62_000_000
    assert rec.filesize_estimated is False

    # Audio formats include M4A and MP3
    containers = {f.container for f in formats if f.kind == "audio"}
    assert containers == {"m4a", "mp3"}


def test_prefers_direct_https_over_hls_m3u8() -> None:
    yt = get_adapter("youtube")
    info = {
        "duration": 100,
        "formats": [
            {
                "format_id": "270",
                "ext": "mp4",
                "vcodec": "avc1.640028",
                "acodec": "none",
                "height": 1080,
                "fps": 25,
                "tbr": 5000,
                "protocol": "m3u8_native",
            },
            {
                "format_id": "137",
                "ext": "mp4",
                "vcodec": "avc1.640028",
                "acodec": "none",
                "height": 1080,
                "fps": 25,
                "tbr": 3200,
                "protocol": "https",
                "filesize": 40_000_000,
            },
            {
                "format_id": "140",
                "ext": "m4a",
                "vcodec": "none",
                "acodec": "mp4a.40.2",
                "abr": 128,
                "protocol": "https",
                "filesize": 2_000_000,
            },
        ],
    }
    formats, rec_id = yt.build_formats(info)
    rec = next(f for f in formats if f.id == rec_id)
    assert rec.id == "video_1080p_137"
    assert rec.filesize_bytes == 42_000_000
    assert rec.filesize_estimated is False


def test_vertical_tiktok_uses_short_side_resolution_label() -> None:
    tt = get_adapter("tiktok")
    info = {
        "duration": 17,
        "formats": [
            {
                "format_id": "bytevc1_720p",
                "ext": "mp4",
                "vcodec": "hvc1",
                "acodec": "mp4a.40.2",
                "width": 720,
                "height": 1280,
                "protocol": "https",
                "filesize": 2_265_546,
            },
            {
                "format_id": "h264_540p",
                "ext": "mp4",
                "vcodec": "avc1",
                "acodec": "mp4a.40.2",
                "width": 576,
                "height": 1024,
                "protocol": "https",
                "filesize": 2_928_268,
            },
        ],
    }
    formats, rec_id = tt.build_formats(info)
    ids = {f.id for f in formats if f.kind == "video"}
    assert "video_720p_bytevc1_720p" in ids
    assert "video_576p_h264_540p" in ids
    assert "video_1280p_bytevc1_720p" not in ids
    rec = next(f for f in formats if f.id == rec_id)
    assert rec.vcodec == "H.264"
    assert "Vertical" in rec.label


def test_real_formats_up_to_4k_supported() -> None:
    yt = get_adapter("youtube")
    info = {
        "duration": 60,
        "formats": [
            {
                "format_id": "313",
                "ext": "webm",
                "vcodec": "vp9",
                "acodec": "none",
                "height": 2160,
                "width": 3840,
                "fps": 30,
                "filesize": 120_000_000,
            },
            {
                "format_id": "137",
                "ext": "mp4",
                "vcodec": "avc1.640028",
                "acodec": "none",
                "height": 1080,
                "width": 1920,
                "fps": 30,
                "filesize": 30_000_000,
            },
            {
                "format_id": "140",
                "ext": "m4a",
                "vcodec": "none",
                "acodec": "mp4a.40.2",
                "abr": 128,
                "filesize": 1_000_000,
            },
        ],
    }
    formats, rec_id = yt.build_formats(info)
    assert any(f.height == 2160 for f in formats)
    # Still defaults to 1080p H.264/AAC even when 4K exists
    rec = next(f for f in formats if f.id == rec_id)
    assert rec.height == 1080


@pytest.mark.parametrize(
    ("msg", "expected"),
    [
        ("This video is private", ErrorCode.PRIVATE_CONTENT),
        ("Sign in to confirm you're not a bot", ErrorCode.LOGIN_REQUIRED),
        ("HTTP Error 429: Too Many Requests", ErrorCode.BLOCKED),
        ("Video unavailable", ErrorCode.UNAVAILABLE),
        ("This video is DRM protected", ErrorCode.DRM_PROTECTED),
        ("ffmpeg is not installed. Aborting.", ErrorCode.FFMPEG_MISSING),
        ("Unable to extract video data; signature extraction failed", ErrorCode.EXTRACTOR_OUTDATED),
        ("Read timed out", ErrorCode.TIMEOUT),
    ],
)
def test_error_mapping(msg: str, expected: ErrorCode) -> None:
    err = map_ytdlp_error(RuntimeError(msg))
    assert err.code == expected
