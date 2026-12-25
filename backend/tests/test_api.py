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

import importlib

import pytest
from fastapi.testclient import TestClient


@pytest.fixture()
def client(tmp_path, monkeypatch):
    """A client whose data folder is a throwaway temp folder."""
    monkeypatch.setenv("DUMBDJ_DATA_DIR", str(tmp_path))
    monkeypatch.setenv("DUMBDJ_MAX_UPLOAD_MB", "1")

    from app import config, db
    from app.api import upload
    from app import main

    # Reload so the modules pick up the environment variables above.
    importlib.reload(config)
    importlib.reload(db)
    importlib.reload(upload)
    importlib.reload(main)

    with TestClient(main.app) as c:
        yield c


def test_health_reports_device(client):
    r = client.get("/api/health")
    assert r.status_code == 200
    body = r.json()
    assert body["status"] == "ok"
    assert body["device"] in {"apple", "cuda", "cpu"}


def test_upload_and_list(client):
    files = [("files", ("song.mp3", b"fake audio bytes", "audio/mpeg"))]
    r = client.post("/api/upload", files=files)
    assert r.status_code == 200
    track = r.json()["tracks"][0]
    assert track["name"] == "song.mp3"

    listed = client.get("/api/tracks").json()["tracks"]
    assert [t["id"] for t in listed] == [track["id"]]


def test_rejects_unsupported_type(client):
    files = [("files", ("notes.txt", b"hello", "text/plain"))]
    r = client.post("/api/upload", files=files)
    assert r.status_code == 400
    assert client.get("/api/tracks").json()["tracks"] == []


def test_rejects_empty_file(client):
    files = [("files", ("empty.wav", b"", "audio/wav"))]
    r = client.post("/api/upload", files=files)
    assert r.status_code == 400


def test_rejects_oversized_file(client):
    big = b"0" * (1024 * 1024 + 10)  # just over the 1 MB test limit
    files = [("files", ("big.wav", big, "audio/wav"))]
    r = client.post("/api/upload", files=files)
    assert r.status_code == 413


def test_path_in_file_name_is_harmless(client, tmp_path):
    files = [("files", ("../../evil.mp3", b"abc", "audio/mpeg"))]
    r = client.post("/api/upload", files=files)
    assert r.status_code == 200
    # Everything must stay inside the data folder.
    outside = [p for p in tmp_path.parent.glob("evil*")]
    assert outside == []
