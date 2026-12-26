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

"""Download the audio of a YouTube video and add it to the song list."""

import shutil
import uuid

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field

from .. import config, db
from ..jobs import manager
from ..youtube import downloader

router = APIRouter()


class DownloadRequest(BaseModel):
    url: str = Field(max_length=300)
    # The person must confirm this for every download.
    rights_confirmed: bool


@router.get("/youtube/status")
def youtube_status() -> dict:
    return {
        "installed": downloader.is_installed(),
        "js_runtime": downloader.has_js_runtime(),
        "max_minutes": config.YOUTUBE_MAX_MINUTES,
    }


@router.post("/youtube/download")
def youtube_download(body: DownloadRequest) -> dict:
    if not downloader.is_installed():
        raise HTTPException(
            status_code=503,
            detail="The YouTube downloader is not installed. Run ./setup.sh again.",
        )
    if not body.rights_confirmed:
        raise HTTPException(
            status_code=400,
            detail="Please confirm that you own this audio or have permission to use it.",
        )
    try:
        url = downloader.check_url(body.url)
    except downloader.YoutubeError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc

    job_id = uuid.uuid4().hex

    def work(set_stage):
        work_dir = config.CACHE_DIR / "youtube" / job_id
        try:
            found = downloader.download(url, work_dir, config.YOUTUBE_MAX_MINUTES, set_stage)
            track_id = uuid.uuid4().hex
            source = found["path"]
            dest = config.UPLOAD_DIR / track_id / f"audio{source.suffix.lower()}"
            dest.parent.mkdir(parents=True, exist_ok=True)
            shutil.move(str(source), dest)
            track = db.add_track(
                track_id,
                f"{found['title']}{dest.suffix}",
                str(dest),
                dest.stat().st_size,
            )
            return {
                "track": track,
                "title": found["title"],
                "duration_seconds": found["duration_seconds"],
                "bitrate_kbps": found["bitrate_kbps"],
                "codec": found["codec"],
            }
        finally:
            shutil.rmtree(work_dir, ignore_errors=True)

    job = manager.submit(work, "YouTube audio", "application/json", job_id=job_id, lane="download")
    return {"job": job.public()}
