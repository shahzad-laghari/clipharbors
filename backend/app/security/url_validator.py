"""Strict URL allowlist, SSRF/private-IP blocking, and safe redirect checking."""

from __future__ import annotations

import ipaddress
import re
import socket
from urllib.parse import urljoin, urlparse, urlunparse

import httpx

from app.errors import AppError, ErrorCode
from app.models import Platform

PLATFORM_HOSTS: dict[Platform, frozenset[str]] = {
    "youtube": frozenset(
        {
            "youtube.com",
            "www.youtube.com",
            "m.youtube.com",
            "youtu.be",
            "music.youtube.com",
        }
    ),
    "tiktok": frozenset(
        {
            "tiktok.com",
            "www.tiktok.com",
            "m.tiktok.com",
            "vm.tiktok.com",
            "vt.tiktok.com",
        }
    ),
    "instagram": frozenset(
        {
            "instagram.com",
            "www.instagram.com",
            "m.instagram.com",
        }
    ),
    "facebook": frozenset(
        {
            "facebook.com",
            "www.facebook.com",
            "m.facebook.com",
            "web.facebook.com",
            "fb.watch",
        }
    ),
}

HOST_TO_PLATFORM: dict[str, Platform] = {
    host: platform for platform, hosts in PLATFORM_HOSTS.items() for host in hosts
}

SHORTENER_HOSTS: frozenset[str] = frozenset(
    {
        "vm.tiktok.com",
        "vt.tiktok.com",
        "fb.watch",
        "youtu.be",
    }
)

CONTROL_CHAR_RE = re.compile(r"[\x00-\x1f\x7f]")
JOB_ID_RE = re.compile(r"^[A-Za-z0-9_-]{16,64}$")


def is_valid_job_id(job_id: str) -> bool:
    return bool(JOB_ID_RE.match(job_id))


def _is_ip_literal(hostname: str) -> bool:
    stripped = hostname.strip("[]")
    try:
        ipaddress.ip_address(stripped)
        return True
    except ValueError:
        return False


def _ensure_public_ip(ip_str: str) -> None:
    try:
        addr = ipaddress.ip_address(ip_str)
    except ValueError as exc:
        raise AppError(ErrorCode.INVALID_LINK, "Invalid network address in URL.") from exc

    # Unwrap IPv4-mapped IPv6 addresses (e.g. ::ffff:127.0.0.1)
    if isinstance(addr, ipaddress.IPv6Address) and addr.ipv4_mapped is not None:
        addr = addr.ipv4_mapped

    if (
        addr.is_private
        or addr.is_loopback
        or addr.is_link_local
        or addr.is_multicast
        or addr.is_reserved
        or addr.is_unspecified
        or not addr.is_global
    ):
        raise AppError(
            ErrorCode.INVALID_LINK,
            "Links pointing to local or private networks are not allowed.",
        )


def validate_url_syntax_and_host(raw_url: str) -> tuple[str, Platform, str]:
    """Validate URL syntax, enforce HTTPS + exact hostname allowlist, and normalize."""
    if not raw_url or not isinstance(raw_url, str):
        raise AppError(ErrorCode.INVALID_LINK)

    cleaned = raw_url.strip()
    if len(cleaned) > 2048 or CONTROL_CHAR_RE.search(cleaned):
        raise AppError(ErrorCode.INVALID_LINK)

    parsed = urlparse(cleaned)

    if parsed.scheme.lower() != "https":
        raise AppError(
            ErrorCode.INVALID_LINK,
            "Only HTTPS links are allowed for security.",
        )

    if parsed.username is not None or parsed.password is not None:
        raise AppError(
            ErrorCode.INVALID_LINK,
            "Links containing usernames or passwords are not allowed.",
        )

    if not parsed.hostname:
        raise AppError(ErrorCode.INVALID_LINK)

    hostname = parsed.hostname.lower().rstrip(".")

    if hostname == "localhost" or hostname.endswith(".local") or _is_ip_literal(hostname):
        raise AppError(
            ErrorCode.INVALID_LINK,
            "Local, private, or IP-address links are not allowed.",
        )

    if parsed.port is not None and parsed.port != 443:
        raise AppError(
            ErrorCode.INVALID_LINK,
            "Non-standard ports are not allowed.",
        )

    platform = HOST_TO_PLATFORM.get(hostname)
    if platform is None:
        raise AppError(ErrorCode.UNSUPPORTED_PLATFORM)

    if not parsed.path or parsed.path == "/":
        raise AppError(
            ErrorCode.INVALID_LINK,
            "Please paste a link to a specific video, not a homepage.",
        )

    # Strip fragments; preserve path and query
    normalized = urlunparse(("https", hostname, parsed.path, "", parsed.query, ""))
    return normalized, platform, hostname


def assert_hostname_resolves_public(hostname: str) -> None:
    """Resolve hostname via DNS and verify every returned IP is globally routable."""
    try:
        infos = socket.getaddrinfo(hostname, 443, type=socket.SOCK_STREAM)
    except socket.gaierror as exc:
        raise AppError(
            ErrorCode.INVALID_LINK,
            "Could not resolve the website address. Please check the link and internet connection.",
        ) from exc

    if not infos:
        raise AppError(ErrorCode.INVALID_LINK, "Website address did not resolve to any IP.")

    seen: set[str] = set()
    for info in infos:
        sockaddr = info[4]
        if not sockaddr:
            continue
        ip_str = str(sockaddr[0])
        if ip_str in seen:
            continue
        seen.add(ip_str)
        _ensure_public_ip(ip_str)


async def validate_url_safe(raw_url: str, *, resolve_redirects: bool = True) -> tuple[str, Platform]:
    """Full validation: syntax + exact allowlist + public DNS + safe redirect hops."""
    normalized, platform, hostname = validate_url_syntax_and_host(raw_url)
    assert_hostname_resolves_public(hostname)

    if not resolve_redirects or hostname not in SHORTENER_HOSTS:
        return normalized, platform

    current_url = normalized
    current_platform = platform
    max_hops = 3

    try:
        async with httpx.AsyncClient(
            follow_redirects=False,
            timeout=httpx.Timeout(4.0, connect=3.0),
            headers={"User-Agent": "Mozilla/5.0"},
        ) as client:
            for _ in range(max_hops):
                resp = await client.head(current_url)
                if resp.status_code not in (301, 302, 303, 307, 308):
                    break
                location = resp.headers.get("location")
                if not location:
                    break
                next_url = urljoin(current_url, location)
                next_norm, next_platform, next_host = validate_url_syntax_and_host(next_url)
                assert_hostname_resolves_public(next_host)
                current_url = next_norm
                current_platform = next_platform
                if next_host not in SHORTENER_HOSTS:
                    break
    except AppError:
        raise
    except httpx.HTTPError:
        # If HEAD is blocked on the shortener, fall back to the already-validated URL
        # so yt-dlp (which also enforces platform extractor rules) can inspect it.
        return normalized, platform

    return current_url, current_platform


def sanitize_thumbnail_url(raw_url: str | None) -> str | None:
    """Only expose safe HTTPS thumbnail URLs (no data:, javascript:, or private IPs)."""
    if not raw_url or not isinstance(raw_url, str):
        return None
    cleaned = raw_url.strip()
    if len(cleaned) > 2048 or CONTROL_CHAR_RE.search(cleaned):
        return None
    parsed = urlparse(cleaned)
    if parsed.scheme.lower() != "https" or not parsed.hostname:
        return None
    hostname = parsed.hostname.lower().rstrip(".")
    if hostname == "localhost" or hostname.endswith(".local") or _is_ip_literal(hostname):
        return None
    return cleaned
