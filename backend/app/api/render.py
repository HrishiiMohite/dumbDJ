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

"""Start a render, check on it, and fetch the finished file."""

import dataclasses
import uuid
from pathlib import Path
from typing import Literal

from fastapi import APIRouter, HTTPException
from fastapi.responses import FileResponse
from pydantic import BaseModel, Field

from .. import config, db
from ..jobs import manager
from ..moods.blend import load_moods
from ..render.pipeline import render
from .moods import MoodWeight, blend_request

router = APIRouter()

_MEDIA_TYPES = {"mp3": "audio/mpeg", "wav": "audio/wav"}


class Overrides(BaseModel):
    """Slider values from the screen. Anything left out keeps the blended mood value."""

    speed: float | None = Field(default=None, ge=0.5, le=1.5)
    reverb_wet: float | None = Field(default=None, ge=0, le=1)
    bass_db: float | None = Field(default=None, ge=-12, le=12)
    lowpass_hz: float | None = Field(default=None, ge=1000, le=20000)
    keep_pitch: bool = False


class RenderRequest(BaseModel):
    track_id: str
    moods: list[MoodWeight] = Field(min_length=1)
    overrides: Overrides = Field(default_factory=Overrides)
    preview: bool = False
    format: Literal["mp3", "wav"] = "mp3"


def _safe_name(text: str) -> str:
    """Keep letters of any language, digits, spaces and a few symbols."""
    cleaned = "".join(c for c in text if c.isalnum() or c in " ._-+")
    cleaned = " ".join(cleaned.split())  # collapse the gaps left by removed characters
    return cleaned.strip(" .") or "song"


@router.post("/render")
def start_render(body: RenderRequest) -> dict:
    track = db.get_track(body.track_id)
    if track is None:
        raise HTTPException(status_code=404, detail="That song was not found.")

    params = blend_request(body.moods)
    changes = {
        key: value
        for key, value in body.overrides.model_dump(exclude={"keep_pitch"}).items()
        if value is not None
    }
    params = dataclasses.replace(params, **changes)

    fmt = "mp3" if body.preview else body.format
    job_id = uuid.uuid4().hex
    moods = load_moods()
    mood_names = " + ".join(moods[m.id].name for m in body.moods if m.weight > 0)
    stem = _safe_name(Path(track["name"]).stem)

    if body.preview:
        download_name = f"{stem} - preview.mp3"
        out_path = config.CACHE_DIR / "previews" / f"{job_id}.mp3"
    else:
        download_name = f"{stem} - {_safe_name(mood_names)}.{fmt}"
        out_path = config.OUTPUT_DIR / job_id / download_name

    src = Path(track["stored_path"])
    keep_pitch = body.overrides.keep_pitch

    def work(set_stage):
        return render(track["id"], src, params, keep_pitch, fmt, body.preview, out_path, set_stage)

    job = manager.submit(work, download_name, _MEDIA_TYPES[fmt], job_id=job_id)
    return {"job": job.public()}


@router.get("/jobs/{job_id}")
def job_status(job_id: str) -> dict:
    job = manager.get(job_id)
    if job is None:
        raise HTTPException(status_code=404, detail="That job was not found.")
    return {"job": job.public()}


@router.get("/jobs/{job_id}/file")
def job_file(job_id: str, download: bool = False) -> FileResponse:
    job = manager.get(job_id)
    if job is None:
        raise HTTPException(status_code=404, detail="That job was not found.")
    if job.status != "done" or job.out_path is None:
        raise HTTPException(status_code=409, detail="This file is not ready yet.")
    return FileResponse(
        job.out_path,
        media_type=job.media_type,
        filename=job.download_name,
        content_disposition_type="attachment" if download else "inline",
    )
