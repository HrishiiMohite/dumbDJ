# dumbDJ
# Copyright (C) 2026 HrishiMohite
#
# This program is free software: you can redistribute it and/or modify it
# under the terms of the GNU General Public License as published by the
# Free Software Foundation, either version 3 of the License, or (at your
# option) any later version.
#
# This program is distributed in the hope that it will be useful, but
# WITHOUT ANY WARRANTY; without even the implied warranty of
# MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE. See the GNU General
# Public License for more details.
#
# You should have received a copy of the GNU General Public License along
# with this program. If not, see <https://www.gnu.org/licenses/>.

"""Download the best audio stream of one YouTube video, using yt-dlp.

The audio is saved exactly as YouTube serves it (usually Opus or AAC). It is not
re-encoded, because converting to a bigger format cannot add quality that the
stream does not have.
"""

import importlib
import importlib.util
import re
import shutil
import subprocess
from pathlib import Path
from typing import Callable
from urllib.parse import parse_qs, urlparse

from .. import config

# Only these hosts are accepted. This also stops the downloader from being pointed
# at any other address on your network.
_ALLOWED_HOSTS = {
    "youtube.com",
    "www.youtube.com",
    "m.youtube.com",
    "music.youtube.com",
    "youtu.be",
}
_VIDEO_ID = re.compile(r"^[A-Za-z0-9_-]{11}$")

# yt-dlp needs a JavaScript runtime to read YouTube. These are the ones it supports,
# with the oldest version it accepts.
_JS_RUNTIMES = {"deno": (2, 3, 0), "bun": (1, 2, 11), "node": (22, 0, 0)}


class YoutubeError(Exception):
    """A problem whose message is safe and useful to show to the user."""


def load_yt_dlp():
    """Import yt-dlp, or return None if it is not installed."""
    if importlib.util.find_spec("yt_dlp") is None:
        return None
    return importlib.import_module("yt_dlp")


def is_installed() -> bool:
    return importlib.util.find_spec("yt_dlp") is not None


def _version_of(command: str) -> tuple[int, ...] | None:
    try:
        out = subprocess.run([command, "--version"], capture_output=True, text=True, timeout=10)
    except (OSError, subprocess.TimeoutExpired):
        return None
    found = re.search(r"(\d+)\.(\d+)\.(\d+)", out.stdout)
    return tuple(int(x) for x in found.groups()) if found else None


def has_js_runtime() -> bool:
    """True if a JavaScript runtime new enough for yt-dlp is installed."""
    for name, minimum in _JS_RUNTIMES.items():
        version = _version_of(name)
        if version and version >= minimum:
            return True
    return False


def check_url(raw: str) -> str:
    """Accept one YouTube video link and return a clean watch link, or raise YoutubeError."""
    parsed = urlparse(raw.strip())
    host = (parsed.hostname or "").lower()
    if parsed.scheme not in ("http", "https") or host not in _ALLOWED_HOSTS:
        raise YoutubeError("Only YouTube video links are supported.")

    path = parsed.path
    if host == "youtu.be":
        video_id = path.strip("/")
    elif path == "/watch":
        video_id = (parse_qs(parsed.query).get("v") or [""])[0]
    elif path.startswith("/shorts/"):
        video_id = path[len("/shorts/") :].strip("/")
    else:
        raise YoutubeError(
            "This is not the link of a single video. Playlists, channels and search pages are not supported."
        )

    if not _VIDEO_ID.match(video_id):
        raise YoutubeError("That does not look like a YouTube video link.")
    # Rebuilding the link from the video id drops everything else, including playlist parts.
    return f"https://www.youtube.com/watch?v={video_id}"


_NETWORK_HINTS = (
    "unable to download",
    "urlopen error",
    "temporary failure",
    "name or service",
    "connection",
    "timed out",
    "proxy",
    "network",
)


def explain(raw_message: str) -> str:
    """Turn a yt-dlp error into a short message for the screen."""
    text = re.sub(r"\x1b\[[0-9;]*m", "", raw_message)
    text = re.sub(r"^ERROR:\s*", "", text.strip())
    lower = text.lower()
    if "private video" in lower:
        return "This video is private."
    if "sign in" in lower or "age-restricted" in lower or "age restricted" in lower:
        return "YouTube asks for a sign-in for this video, so it cannot be downloaded here."
    if "unavailable" in lower or "removed" in lower or "not available" in lower:
        return "This video is unavailable."
    if "live" in lower and "stream" in lower:
        return "Live streams cannot be downloaded."
    if any(hint in lower for hint in _NETWORK_HINTS):
        return "Could not reach YouTube. Check your internet connection and try again."
    short = text.splitlines()[-1][:200] if text else "unknown error"
    return (
        f"YouTube did not allow this download ({short}). "
        "If it keeps failing, update the downloader: see the README."
    )


def download(
    url: str,
    work_dir: Path,
    max_minutes: int,
    set_stage: Callable[[str], None],
) -> dict:
    """Download the audio of one video into work_dir and describe what was saved.

    `url` must already have passed check_url().
    """
    yt_dlp = load_yt_dlp()
    if yt_dlp is None:
        raise YoutubeError("The YouTube downloader is not installed. Run ./setup.sh again.")

    work_dir.mkdir(parents=True, exist_ok=True)
    checked = {"done": False}

    def on_progress(data: dict) -> None:
        if data.get("status") != "downloading":
            return
        if not checked["done"]:
            # The first progress report arrives once yt-dlp knows the video's details,
            # so this is the earliest point to refuse a video that is too long.
            checked["done"] = True
            info = data.get("info_dict") or {}
            if info.get("is_live"):
                raise YoutubeError("Live streams cannot be downloaded.")
            duration = info.get("duration") or 0
            if duration > max_minutes * 60:
                raise YoutubeError(
                    f"This video is {round(duration / 60)} minutes long. "
                    f"The limit is {max_minutes} minutes."
                )
        done = data.get("downloaded_bytes") or 0
        total = data.get("total_bytes") or data.get("total_bytes_estimate") or 0
        if total:
            set_stage(f"Downloading {min(100, round(100 * done / total))}%")
        else:
            set_stage("Downloading")

    options = {
        # The stream with the highest audio quality, in whatever format it comes in.
        "format": "bestaudio/best",
        "noplaylist": True,
        "quiet": True,
        "no_warnings": True,
        "noprogress": True,
        "outtmpl": str(work_dir / "audio.%(ext)s"),
        "restrictfilenames": True,
        "overwrites": True,
        "socket_timeout": 30,
        "retries": 3,
        "progress_hooks": [on_progress],
        "js_runtimes": {name: {} for name in _JS_RUNTIMES},
    }

    set_stage("Looking up the video")
    try:
        with yt_dlp.YoutubeDL(options) as ydl:
            info = ydl.extract_info(url, download=True)
    except YoutubeError:
        raise
    except yt_dlp.utils.DownloadError as exc:
        raise YoutubeError(explain(str(exc))) from exc

    # The early check above is the main guard. This one catches a video whose length
    # was only known once the download had finished.
    if (info.get("duration") or 0) > max_minutes * 60 or info.get("is_live"):
        shutil.rmtree(work_dir, ignore_errors=True)
        raise YoutubeError(
            f"This video is longer than the {max_minutes}-minute limit, or is a live stream."
        )

    set_stage("Saving")
    files = [p for p in work_dir.glob("audio.*") if p.suffix not in (".part", ".ytdl", ".temp")]
    if not files:
        raise YoutubeError("The download finished but no audio file was found.")
    audio = max(files, key=lambda p: p.stat().st_size)
    if audio.suffix.lower() not in config.ALLOWED_EXTENSIONS:
        raise YoutubeError(f"YouTube sent audio in a format dumbDJ cannot read ({audio.suffix}).")

    bitrate = info.get("abr")
    return {
        "path": audio,
        "title": _clean_title(info.get("title") or "YouTube audio"),
        "duration_seconds": info.get("duration"),
        "bitrate_kbps": round(bitrate) if bitrate else None,
        "codec": (info.get("acodec") or "").split(".")[0] or None,
    }


def _clean_title(title: str) -> str:
    """Remove control characters and keep the title to a sensible length."""
    cleaned = "".join(c for c in title if c.isprintable()).strip()
    return cleaned[:150] or "YouTube audio"
