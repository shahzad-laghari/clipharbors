"""TikTok platform adapter."""

from __future__ import annotations

from urllib.parse import urlparse, urlunparse

from app.adapters.base import PlatformAdapter
from app.models import Platform


class TikTokAdapter(PlatformAdapter):
    platform: Platform = "tiktok"
    display_name: str = "TikTok"

    def normalize_url(self, url: str) -> str:
        parsed = urlparse(url)
        # Drop tracking query parameters for cleaner cache keys
        return urlunparse(("https", (parsed.hostname or "www.tiktok.com").lower(), parsed.path, "", "", ""))
