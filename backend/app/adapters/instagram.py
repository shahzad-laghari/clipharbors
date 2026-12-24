"""Instagram platform adapter."""

from __future__ import annotations

from urllib.parse import urlparse, urlunparse

from app.adapters.base import PlatformAdapter
from app.models import Platform


class InstagramAdapter(PlatformAdapter):
    platform: Platform = "instagram"
    display_name: str = "Instagram"

    def normalize_url(self, url: str) -> str:
        parsed = urlparse(url)
        path = parsed.path.rstrip("/") + "/"
        return urlunparse(("https", "www.instagram.com", path, "", "", ""))
