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

"""Upload and list tracks."""

import uuid
from pathlib import Path

from fastapi import APIRouter, File, HTTPException, UploadFile

from .. import config, db

router = APIRouter()

_CHUNK = 1024 * 1024  # read uploads 1 MB at a time


@router.post("/upload")
async def upload_tracks(files: list[UploadFile] = File(...)) -> dict:
    """Save one or more audio files. Returns the saved tracks."""
    # Check every file name first so a bad one does not leave half a batch saved.
    for f in files:
        ext = Path(f.filename or "").suffix.lower()
        if ext not in config.ALLOWED_EXTENSIONS:
            allowed = ", ".join(sorted(config.ALLOWED_EXTENSIONS))
            raise HTTPException(
                status_code=400,
                detail=f"'{f.filename}' is not a supported file type. Allowed: {allowed}",
            )

    config.ensure_dirs()
    limit = config.MAX_UPLOAD_MB * 1024 * 1024
    saved = []

    for f in files:
        ext = Path(f.filename or "").suffix.lower()
        track_id = uuid.uuid4().hex
        # The stored name is generated, so the user's file name never touches the disk path.
        dest = config.UPLOAD_DIR / track_id / f"audio{ext}"
        dest.parent.mkdir(parents=True, exist_ok=True)

        size = 0
        too_big = False
        with open(dest, "wb") as out:
            while chunk := await f.read(_CHUNK):
                size += len(chunk)
                if size > limit:
                    too_big = True
                    break
                out.write(chunk)

        if too_big or size == 0:
            dest.unlink(missing_ok=True)
            dest.parent.rmdir()
            if too_big:
                raise HTTPException(
                    status_code=413,
                    detail=f"'{f.filename}' is larger than {config.MAX_UPLOAD_MB} MB.",
                )
            raise HTTPException(status_code=400, detail=f"'{f.filename}' is empty.")

        saved.append(db.add_track(track_id, f.filename or "untitled", str(dest), size))

    return {"tracks": saved}


@router.get("/tracks")
def get_tracks() -> dict:
    return {"tracks": db.list_tracks()}
