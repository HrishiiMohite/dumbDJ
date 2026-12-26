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

"""YouTube downloader tests. YouTube itself is replaced by a stand-in, so no network is used."""

import importlib
import io
import shutil
import time
import wave
from pathlib import Path
from types import SimpleNamespace

import numpy as np
import pytest
import yt_dlp
from fastapi.testclient import TestClient

from app.youtube import downloader

GOOD = "https://www.youtube.com/watch?v=dQw4w9WgXcQ"


@pytest.fixture()
def client(tmp_path, monkeypatch):
    monkeypatch.setenv("DUMBDJ_DATA_DIR", str(tmp_path))
    from app import config, main

    importlib.reload(config)
    with TestClient(main.app) as c:
        yield c


def _tone_wav() -> bytes:
    sr = 44100
    t = np.arange(sr * 3) / sr
    samples = (0.4 * np.sin(2 * np.pi * 440 * t) * 32767).astype("<i2")
    buf = io.BytesIO()
    with wave.open(buf, "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(sr)
        w.writeframes(samples.tobytes())
    return buf.getvalue()


INFO = {
    "title": "My Song",
    "duration": 200,
    "abr": 128.6,
    "acodec": "mp4a.40.2",
    "is_live": False,
}


def fake_youtube(monkeypatch, info=None, raises=None, ext="m4a"):
    """Replace yt-dlp with a stand-in that behaves like a successful or failing download."""

    class FakeYDL:
        last = None

        def __init__(self, opts):
            self.opts = opts
            FakeYDL.last = self

        def __enter__(self):
            return self

        def __exit__(self, *_):
            return False

        def extract_info(self, url, download=True):
            self.url = url
            if raises:
                raise raises
            data = {**INFO, **(info or {})}
            for hook in self.opts["progress_hooks"]:
                hook({"status": "downloading", "downloaded_bytes": 50, "total_bytes": 100, "info_dict": data})
            out = Path(self.opts["outtmpl"].replace("%(ext)s", ext))
            out.write_bytes(_tone_wav())
            return data

    fake = SimpleNamespace(YoutubeDL=FakeYDL, utils=yt_dlp.utils)
    monkeypatch.setattr(downloader, "load_yt_dlp", lambda: fake)
    return FakeYDL


def _post(client, **overrides):
    body = {"url": GOOD, "rights_confirmed": True, **overrides}
    return client.post("/api/youtube/download", json=body)


def _finish(client, response):
    assert response.status_code == 200, response.text
    job_id = response.json()["job"]["id"]
    for _ in range(100):
        job = client.get(f"/api/jobs/{job_id}").json()["job"]
        if job["status"] in ("done", "error"):
            return job
        time.sleep(0.1)
    raise AssertionError("The job did not finish")


# --- link checking ---------------------------------------------------------


@pytest.mark.parametrize(
    "link",
    [
        "https://www.youtube.com/watch?v=dQw4w9WgXcQ",
        "https://www.youtube.com/watch?v=dQw4w9WgXcQ&list=PLabc123&index=4",
        "https://youtu.be/dQw4w9WgXcQ?si=tracking",
        "https://m.youtube.com/watch?v=dQw4w9WgXcQ",
        "https://music.youtube.com/watch?v=dQw4w9WgXcQ&si=x",
        "https://www.youtube.com/shorts/dQw4w9WgXcQ",
        "  https://youtu.be/dQw4w9WgXcQ  ",
    ],
)
def test_good_links_become_one_clean_watch_link(link):
    assert downloader.check_url(link) == GOOD


@pytest.mark.parametrize(
    "link",
    [
        "",
        "not a link",
        "https://example.com/watch?v=dQw4w9WgXcQ",
        "https://youtube.com.evil.com/watch?v=dQw4w9WgXcQ",
        "https://evil.com/?u=youtube.com/watch?v=dQw4w9WgXcQ",
        "http://127.0.0.1:8000/watch?v=dQw4w9WgXcQ",
        "file:///etc/passwd",
        "javascript:alert(1)",
        "https://www.youtube.com/playlist?list=PL12345",
        "https://www.youtube.com/@somechannel",
        "https://www.youtube.com/results?search_query=song",
        "https://www.youtube.com/watch",
        "https://www.youtube.com/watch?v=short",
        "https://www.youtube.com/watch?v=dQw4w9WgXcQ%0Aextra",
    ],
)
def test_bad_links_are_refused(link):
    with pytest.raises(downloader.YoutubeError):
        downloader.check_url(link)


# --- the API ---------------------------------------------------------------


def test_status_endpoint(client):
    body = client.get("/api/youtube/status").json()
    assert body["installed"] is True
    assert body["max_minutes"] == 60
    assert isinstance(body["js_runtime"], bool)


def test_rights_box_is_required(client, monkeypatch):
    fake_youtube(monkeypatch)
    r = _post(client, rights_confirmed=False)
    assert r.status_code == 400
    assert "permission" in r.json()["detail"]


def test_bad_link_is_a_400_and_starts_nothing(client, monkeypatch):
    fake = fake_youtube(monkeypatch)
    r = _post(client, url="https://example.com/watch?v=dQw4w9WgXcQ")
    assert r.status_code == 400
    assert fake.last is None


def test_download_adds_a_normal_song(client, monkeypatch, tmp_path):
    fake = fake_youtube(monkeypatch)
    job = _finish(client, _post(client, url="https://youtu.be/dQw4w9WgXcQ?list=PLxyz"))

    assert job["status"] == "done", job
    result = job["result"]
    assert result["title"] == "My Song"
    assert result["codec"] == "mp4a"
    assert result["bitrate_kbps"] == 129
    assert result["track"]["name"] == "My Song.m4a"

    # It asked for the best audio and for one video only, from the cleaned-up link.
    assert fake.last.opts["format"] == "bestaudio/best"
    assert fake.last.opts["noplaylist"] is True
    assert fake.last.url == GOOD

    # It is in the song list, stored under uploads, and the work folder is gone.
    listed = client.get("/api/tracks").json()["tracks"]
    assert [t["name"] for t in listed] == ["My Song.m4a"]
    assert any((tmp_path / "uploads").rglob("audio.m4a"))
    assert not any((tmp_path / "cache" / "youtube").rglob("audio.*"))


@pytest.mark.skipif(shutil.which("ffmpeg") is None, reason="FFmpeg is not installed")
def test_downloaded_song_can_be_rendered_like_any_other(client, monkeypatch):
    fake_youtube(monkeypatch)
    track = _finish(client, _post(client))["result"]["track"]

    r = client.post(
        "/api/render",
        json={"track_id": track["id"], "moods": [{"id": "romantic", "weight": 100}], "preview": True},
    )
    job_id = r.json()["job"]["id"]
    for _ in range(100):
        job = client.get(f"/api/jobs/{job_id}").json()["job"]
        if job["status"] in ("done", "error"):
            break
        time.sleep(0.1)
    assert job["status"] == "done", job


def test_video_over_the_limit_is_refused(client, monkeypatch):
    fake_youtube(monkeypatch, info={"duration": 61 * 60})
    job = _finish(client, _post(client))
    assert job["status"] == "error"
    assert "61 minutes" in job["error"] and "60" in job["error"]
    assert client.get("/api/tracks").json()["tracks"] == []


def test_live_stream_is_refused(client, monkeypatch):
    fake_youtube(monkeypatch, info={"is_live": True})
    job = _finish(client, _post(client))
    assert job["status"] == "error"
    assert "Live" in job["error"]


@pytest.mark.parametrize(
    "message, expected",
    [
        ("ERROR: [youtube] dQw4w9WgXcQ: Private video. Sign in if you've been granted access", "private"),
        ("ERROR: [youtube] dQw4w9WgXcQ: Video unavailable", "unavailable"),
        ("ERROR: [youtube] dQw4w9WgXcQ: Sign in to confirm your age", "sign-in"),
        ("ERROR: [youtube] dQw4w9WgXcQ: Unable to download webpage: <urlopen error timed out>", "Could not reach YouTube"),
        ("ERROR: something strange happened", "update the downloader"),
    ],
)
def test_youtube_errors_become_plain_messages(client, monkeypatch, message, expected):
    fake_youtube(monkeypatch, raises=yt_dlp.utils.DownloadError(message))
    job = _finish(client, _post(client))
    assert job["status"] == "error"
    assert expected in job["error"]
    assert "ERROR:" not in job["error"]


def test_downloads_do_not_wait_for_renders(client):
    from app.jobs import manager

    assert manager._executors["render"] is not manager._executors["download"]
