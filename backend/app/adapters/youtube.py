"""YouTube platform adapter."""

from __future__ import annotations

from urllib.parse import parse_qs, urlparse

from app.adapters.base import PlatformAdapter
from app.models import Platform


class YouTubeAdapter(PlatformAdapter):
    platform: Platform = "youtube"
    display_name: str = "YouTube"

    def normalize_url(self, url: str) -> str:
        parsed = urlparse(url)
        host = (parsed.hostname or "").lower()
        path = parsed.path

        if host == "youtu.be":
            video_id = path.strip("/").split("/")[0]
            if video_id:
                return f"https://www.youtube.com/watch?v={video_id}"

        if path.startswith("/shorts/"):
            video_id = path.split("/shorts/", 1)[1].split("/")[0]
            if video_id:
                return f"https://www.youtube.com/watch?v={video_id}"

        if path == "/watch":
            qs = parse_qs(parsed.query)
            v_vals = qs.get("v")
            if v_vals and v_vals[0]:
                return f"https://www.youtube.com/watch?v={v_vals[0]}"

        return url
