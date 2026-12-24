"""Facebook platform adapter."""

from __future__ import annotations

from urllib.parse import parse_qs, urlencode, urlparse, urlunparse

from app.adapters.base import PlatformAdapter
from app.models import Platform


class FacebookAdapter(PlatformAdapter):
    platform: Platform = "facebook"
    display_name: str = "Facebook"

    def normalize_url(self, url: str) -> str:
        parsed = urlparse(url)
        host = (parsed.hostname or "www.facebook.com").lower()
        qs = parse_qs(parsed.query)
        keep = {}
        if "v" in qs:
            keep["v"] = qs["v"][0]
        if "story_fbid" in qs:
            keep["story_fbid"] = qs["story_fbid"][0]
        if "id" in qs and "story_fbid" in qs:
            keep["id"] = qs["id"][0]
        query = urlencode(keep) if keep else ""
        return urlunparse(("https", host, parsed.path, "", query, ""))
