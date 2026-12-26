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

"""SQLite storage for uploaded tracks."""

import sqlite3
from contextlib import contextmanager
from datetime import datetime, timezone
from typing import Iterator

from . import config

_SCHEMA = """
CREATE TABLE IF NOT EXISTS tracks (
    id            TEXT PRIMARY KEY,
    original_name TEXT NOT NULL,
    stored_path   TEXT NOT NULL,
    size_bytes    INTEGER NOT NULL,
    created_at    TEXT NOT NULL
);
"""


@contextmanager
def connect() -> Iterator[sqlite3.Connection]:
    """Open the database, commit on success, always close."""
    conn = sqlite3.connect(config.DB_PATH)
    conn.row_factory = sqlite3.Row
    try:
        yield conn
        conn.commit()
    finally:
        conn.close()


def init_db() -> None:
    with connect() as conn:
        conn.executescript(_SCHEMA)


def add_track(track_id: str, original_name: str, stored_path: str, size_bytes: int) -> dict:
    created_at = datetime.now(timezone.utc).isoformat()
    with connect() as conn:
        conn.execute(
            "INSERT INTO tracks (id, original_name, stored_path, size_bytes, created_at)"
            " VALUES (?, ?, ?, ?, ?)",
            (track_id, original_name, stored_path, size_bytes, created_at),
        )
    return {
        "id": track_id,
        "name": original_name,
        "size_bytes": size_bytes,
        "created_at": created_at,
    }


def get_track(track_id: str) -> dict | None:
    """Return one track including where its file is stored, or None."""
    with connect() as conn:
        row = conn.execute(
            "SELECT id, original_name, stored_path FROM tracks WHERE id = ?",
            (track_id,),
        ).fetchone()
    if row is None:
        return None
    return {"id": row["id"], "name": row["original_name"], "stored_path": row["stored_path"]}


def list_tracks() -> list[dict]:
    with connect() as conn:
        rows = conn.execute(
            "SELECT id, original_name, size_bytes, created_at FROM tracks"
            " ORDER BY created_at DESC"
        ).fetchall()
    return [
        {
            "id": r["id"],
            "name": r["original_name"],
            "size_bytes": r["size_bytes"],
            "created_at": r["created_at"],
        }
        for r in rows
    ]
