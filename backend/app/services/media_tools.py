"""FFmpeg, ffprobe, and Deno detection and safe subprocess inspection."""

from __future__ import annotations

import json
import re
import subprocess
from pathlib import Path
from typing import Any

from app.config import settings

MIN_DENO_VERSION = (2, 3, 0)
SEMVER_RE = re.compile(r"(\d+)\.(\d+)\.(\d+)")


def parse_deno_version(output: str) -> tuple[str | None, bool]:
    """Parse `deno --version` output and check >= 2.3.0 requirement."""
    match = SEMVER_RE.search(output)
    if not match:
        return None, False
    major, minor, patch = int(match.group(1)), int(match.group(2)), int(match.group(3))
    return f"{major}.{minor}.{patch}", (major, minor, patch) >= MIN_DENO_VERSION


def get_deno_status() -> tuple[bool, str | None, bool]:
    deno = settings.deno_path
    if not deno:
        return False, None, False
    try:
        proc = subprocess.run(
            [deno, "--version"],
            capture_output=True,
            text=True,
            timeout=5,
            shell=False,
            check=False,
        )
        if proc.returncode != 0:
            return True, None, False
        version, meets_min = parse_deno_version(proc.stdout or proc.stderr)
        return True, version, meets_min
    except (OSError, subprocess.SubprocessError):
        return False, None, False


def get_ffmpeg_status() -> tuple[bool, bool]:
    return (settings.ffmpeg_path is not None), (settings.ffprobe_path is not None)


def probe_media_file(file_path: Path) -> dict[str, Any] | None:
    """Run ffprobe safely (shell=False) and return basic stream info."""
    ffprobe = settings.ffprobe_path
    if not ffprobe or not file_path.is_file():
        return None
    try:
        proc = subprocess.run(
            [
                ffprobe,
                "-v",
                "error",
                "-print_format",
                "json",
                "-show_format",
                "-show_streams",
                str(file_path),
            ],
            capture_output=True,
            text=True,
            timeout=20,
            shell=False,
            check=False,
        )
        if proc.returncode != 0:
            return None
        return json.loads(proc.stdout)
    except (OSError, subprocess.SubprocessError, ValueError):
        return None
