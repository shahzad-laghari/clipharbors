"""Registry mapping supported platforms to their adapter instances."""

from __future__ import annotations

from app.adapters.base import PlatformAdapter
from app.adapters.facebook import FacebookAdapter
from app.adapters.instagram import InstagramAdapter
from app.adapters.tiktok import TikTokAdapter
from app.adapters.youtube import YouTubeAdapter
from app.errors import AppError, ErrorCode
from app.models import Platform

_ADAPTERS: dict[Platform, PlatformAdapter] = {
    "youtube": YouTubeAdapter(),
    "tiktok": TikTokAdapter(),
    "instagram": InstagramAdapter(),
    "facebook": FacebookAdapter(),
}


def get_adapter(platform: Platform) -> PlatformAdapter:
    adapter = _ADAPTERS.get(platform)
    if adapter is None:
        raise AppError(ErrorCode.UNSUPPORTED_PLATFORM)
    return adapter
