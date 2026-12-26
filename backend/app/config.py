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

"""Paths and settings. Override the data folder with DUMBDJ_DATA_DIR."""

import os
from pathlib import Path

APP_NAME = "dumbDJ"

# Repo root is two levels above this file: <root>/backend/app/config.py
ROOT_DIR = Path(__file__).resolve().parents[2]

DATA_DIR = Path(os.environ.get("DUMBDJ_DATA_DIR", ROOT_DIR / "data")).resolve()
UPLOAD_DIR = DATA_DIR / "uploads"
CACHE_DIR = DATA_DIR / "cache"
OUTPUT_DIR = DATA_DIR / "outputs"
DB_PATH = DATA_DIR / "dumbdj.db"

# Largest single upload, in megabytes.
MAX_UPLOAD_MB = int(os.environ.get("DUMBDJ_MAX_UPLOAD_MB", "200"))

# .webm and .opus are what YouTube audio usually arrives as.
ALLOWED_EXTENSIONS = {".mp3", ".wav", ".flac", ".m4a", ".aac", ".ogg", ".webm", ".opus"}

# Longest YouTube video the downloader accepts, in minutes.
YOUTUBE_MAX_MINUTES = int(os.environ.get("DUMBDJ_YOUTUBE_MAX_MINUTES", "60"))


def ensure_dirs() -> None:
    """Create the data folders if they do not exist yet."""
    for folder in (DATA_DIR, UPLOAD_DIR, CACHE_DIR, OUTPUT_DIR):
        folder.mkdir(parents=True, exist_ok=True)
