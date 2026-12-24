"""Security tests: URL allowlist, SSRF/private IP blocking, redirects, filenames, rate limits."""

from __future__ import annotations

import socket
from unittest.mock import patch

import httpx
import pytest

from app.errors import AppError, ErrorCode
from app.security.filename import build_content_disposition, sanitize_filename
from app.security.rate_limit import RateLimiter
from app.security.url_validator import (
    assert_hostname_resolves_public,
    is_valid_job_id,
    sanitize_thumbnail_url,
    validate_url_safe,
    validate_url_syntax_and_host,
)


@pytest.mark.parametrize(
    ("url", "expected_platform"),
    [
        ("https://www.youtube.com/watch?v=dQw4w9WgXcQ", "youtube"),
        ("https://youtu.be/dQw4w9WgXcQ", "youtube"),
        ("https://m.youtube.com/shorts/abc123", "youtube"),
        ("https://music.youtube.com/watch?v=xyz", "youtube"),
        ("https://www.tiktok.com/@user/video/1234567890", "tiktok"),
        ("https://vm.tiktok.com/ZM12345/", "tiktok"),
        ("https://vt.tiktok.com/ZS12345/", "tiktok"),
        ("https://www.instagram.com/reel/Cx12345/", "instagram"),
        ("https://instagram.com/p/Cx12345/", "instagram"),
        ("https://www.facebook.com/watch/?v=123456", "facebook"),
        ("https://fb.watch/abc123/", "facebook"),
        ("https://m.facebook.com/reel/999", "facebook"),
    ],
)
def test_valid_urls_accepted(url: str, expected_platform: str) -> None:
    norm, platform, _host = validate_url_syntax_and_host(url)
    assert norm.startswith("https://")
    assert platform == expected_platform


@pytest.mark.parametrize(
    "bad_url",
    [
        "",
        "http://www.youtube.com/watch?v=abc",  # non-HTTPS
        "ftp://www.youtube.com/watch?v=abc",
        "javascript:alert(1)",
        "file:///C:/Windows/win.ini",
        "https://localhost/watch?v=abc",
        "https://127.0.0.1/watch?v=abc",
        "https://[::1]/watch?v=abc",
        "https://169.254.169.254/latest/meta-data/",
        "https://192.168.1.10/video.mp4",
        "https://10.0.0.5/video.mp4",
        "https://user:pass@www.youtube.com/watch?v=abc",
        "https://www.youtube.com:8443/watch?v=abc",
        "https://evil-youtube.com/watch?v=abc",
        "https://www.youtube.com.evil.com/watch?v=abc",
        "https://example.com/video",
        "https://www.youtube.com/",  # homepage only
        "https://www.youtube.com/watch?v=abc\r\nInjected: yes",
    ],
)
def test_invalid_or_unsafe_urls_rejected(bad_url: str) -> None:
    with pytest.raises(AppError) as exc_info:
        validate_url_syntax_and_host(bad_url)
    assert exc_info.value.code in (ErrorCode.INVALID_LINK, ErrorCode.UNSUPPORTED_PLATFORM)


@pytest.mark.parametrize(
    "private_ip",
    ["127.0.0.1", "10.0.0.1", "172.16.0.1", "192.168.1.1", "169.254.169.254", "::1", "::ffff:127.0.0.1"],
)
def test_private_dns_resolution_blocked(private_ip: str) -> None:
    family = socket.AF_INET6 if ":" in private_ip else socket.AF_INET
    fake_info = [(family, socket.SOCK_STREAM, 6, "", (private_ip, 443))]
    with patch("app.security.url_validator.socket.getaddrinfo", return_value=fake_info):
        with pytest.raises(AppError) as exc_info:
            assert_hostname_resolves_public("www.youtube.com")
        assert exc_info.value.code == ErrorCode.INVALID_LINK


def test_public_dns_resolution_allowed() -> None:
    fake_info = [(socket.AF_INET, socket.SOCK_STREAM, 6, "", ("142.250.190.46", 443))]
    with patch("app.security.url_validator.socket.getaddrinfo", return_value=fake_info):
        assert_hostname_resolves_public("www.youtube.com")


async def test_unsafe_redirect_blocked() -> None:
    fake_public = [(socket.AF_INET, socket.SOCK_STREAM, 6, "", ("142.250.190.46", 443))]

    class FakeClient:
        def __init__(self, *args, **kwargs):
            pass

        async def __aenter__(self):
            return self

        async def __aexit__(self, *args):
            return False

        async def head(self, _url: str):
            return httpx.Response(302, headers={"location": "http://127.0.0.1/secret"})

    with (
        patch("app.security.url_validator.socket.getaddrinfo", return_value=fake_public),
        patch("app.security.url_validator.httpx.AsyncClient", FakeClient),
    ):
        with pytest.raises(AppError) as exc_info:
            await validate_url_safe("https://vm.tiktok.com/ZM12345/")
        assert exc_info.value.code == ErrorCode.INVALID_LINK


def test_filename_sanitization() -> None:
    assert sanitize_filename("../../etc/passwd", "mp4") == "etc passwd.mp4"
    assert sanitize_filename('My Video: Part <1> | "HD"?*', "mp4") == "My Video Part 1 HD.mp4"
    assert sanitize_filename("CON", "mp4") == "clipharbor_video.mp4"
    assert sanitize_filename("nul", "mp3") == "clipharbor_video.mp3"
    assert sanitize_filename("   ...  ", "m4a") == "clipharbor_video.m4a"
    long_name = sanitize_filename("a" * 200, "mp4")
    assert len(long_name) <= 104
    cd = build_content_disposition("میری ویڈیو.mp4")
    assert "attachment;" in cd
    assert "filename*=UTF-8''" in cd


def test_job_id_validation() -> None:
    assert is_valid_job_id("abcDEF_123456-7890xyz")
    assert not is_valid_job_id("../etc/passwd")
    assert not is_valid_job_id("short")
    assert not is_valid_job_id("bad id with spaces!!")


def test_thumbnail_sanitization() -> None:
    assert sanitize_thumbnail_url("https://i.ytimg.com/vi/abc/hqdefault.jpg") is not None
    assert sanitize_thumbnail_url("http://i.ytimg.com/vi/abc/hqdefault.jpg") is None
    assert sanitize_thumbnail_url("javascript:alert(1)") is None
    assert sanitize_thumbnail_url("https://127.0.0.1/img.jpg") is None


def test_rate_limiter_enforces_limit() -> None:
    limiter = RateLimiter(max_requests=2, window_seconds=60)
    limiter.check("127.0.0.1")
    limiter.check("127.0.0.1")
    with pytest.raises(AppError) as exc_info:
        limiter.check("127.0.0.1")
    assert exc_info.value.code == ErrorCode.RATE_LIMITED
