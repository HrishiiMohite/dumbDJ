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

"""FastAPI entry point. Run with: uvicorn app.main:app --host 127.0.0.1 --port 8000"""

import shutil
from contextlib import asynccontextmanager

from fastapi import FastAPI

from . import __version__, config, db
from .api import moods, render, upload, youtube
from .device import detect_device


@asynccontextmanager
async def lifespan(_app: FastAPI):
    config.ensure_dirs()
    # Previews are throwaway files, so start each run with an empty folder.
    shutil.rmtree(config.CACHE_DIR / "previews", ignore_errors=True)
    shutil.rmtree(config.CACHE_DIR / "youtube", ignore_errors=True)
    db.init_db()
    yield


app = FastAPI(title=config.APP_NAME, version=__version__, lifespan=lifespan)
app.include_router(upload.router, prefix="/api")
app.include_router(moods.router, prefix="/api")
app.include_router(render.router, prefix="/api")
app.include_router(youtube.router, prefix="/api")


@app.get("/api/health")
def health() -> dict:
    return {
        "status": "ok",
        "app": config.APP_NAME,
        "version": __version__,
        **detect_device(),
    }
