"""Safe filename sanitization for Windows/POSIX and RFC 5987 Content-Disposition."""

from __future__ import annotations

import re
import unicodedata
from urllib.parse import quote

INVALID_CHARS_RE = re.compile(r'[<>:"/\\|?*\x00-\x1f\x7f]')
WHITESPACE_RE = re.compile(r"\s+")
DOTS_SPACES_RE = re.compile(r"^[\s.]+|[\s.]+$")

WINDOWS_RESERVED_NAMES = frozenset(
    {
        "CON",
        "PRN",
        "AUX",
        "NUL",
        *(f"COM{i}" for i in range(1, 10)),
        *(f"LPT{i}" for i in range(1, 10)),
    }
)


def sanitize_filename(title: str | None, ext: str, *, max_stem_length: int = 100) -> str:
    """Build a safe download filename with no traversal or reserved Windows names."""
    clean_ext = re.sub(r"[^a-zA-Z0-9]", "", ext).lower() or "mp4"
    stem = (title or "video").strip()
    stem = unicodedata.normalize("NFKC", stem)
    stem = stem.replace("/", " ").replace("\\", " ")
    stem = INVALID_CHARS_RE.sub("", stem)
    stem = WHITESPACE_RE.sub(" ", stem)
    stem = DOTS_SPACES_RE.sub("", stem)

    if not stem or stem.upper() in WINDOWS_RESERVED_NAMES:
        stem = "clipharbor_video"

    if len(stem) > max_stem_length:
        stem = stem[:max_stem_length].rstrip(" .")

    if not stem or stem.upper() in WINDOWS_RESERVED_NAMES:
        stem = "clipharbor_video"

    return f"{stem}.{clean_ext}"


def build_content_disposition(filename: str) -> str:
    """Return a safe Content-Disposition header supporting Unicode titles."""
    ascii_fallback = (
        unicodedata.normalize("NFKD", filename)
        .encode("ascii", "ignore")
        .decode("ascii")
    )
    ascii_fallback = INVALID_CHARS_RE.sub("", ascii_fallback).strip()
    if not ascii_fallback or ascii_fallback.startswith("."):
        ext = filename.rsplit(".", 1)[-1] if "." in filename else "mp4"
        ascii_fallback = f"clipharbor_video.{ext}"

    utf8_encoded = quote(filename, safe="")
    return f"attachment; filename=\"{ascii_fallback}\"; filename*=UTF-8''{utf8_encoded}"
