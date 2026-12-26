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

"""Renders real audio end to end: upload, render, poll, download, measure."""

import importlib
import io
import shutil
import time
import wave

import numpy as np
import pytest
from fastapi.testclient import TestClient

pytestmark = pytest.mark.skipif(shutil.which("ffmpeg") is None, reason="FFmpeg is not installed")

SR = 44100
TONE_HZ = 440.0
SECONDS = 10


@pytest.fixture()
def client(tmp_path, monkeypatch):
    monkeypatch.setenv("DUMBDJ_DATA_DIR", str(tmp_path))
    from app import config, main

    importlib.reload(config)
    with TestClient(main.app) as c:
        yield c


def _tone_wav() -> bytes:
    t = np.arange(SR * SECONDS) / SR
    samples = (0.4 * np.sin(2 * np.pi * TONE_HZ * t) * 32767).astype("<i2")
    stereo = np.repeat(samples[:, None], 2, axis=1)
    buf = io.BytesIO()
    with wave.open(buf, "wb") as w:
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes(stereo.tobytes())
    return buf.getvalue()


def _upload(client) -> str:
    r = client.post("/api/upload", files=[("files", ("tone.wav", _tone_wav(), "audio/wav"))])
    return r.json()["tracks"][0]["id"]


def _render(client, track_id, **body):
    payload = {"track_id": track_id, "format": "wav", "preview": True, **body}
    r = client.post("/api/render", json=payload)
    assert r.status_code == 200, r.text
    job_id = r.json()["job"]["id"]
    for _ in range(300):
        job = client.get(f"/api/jobs/{job_id}").json()["job"]
        if job["status"] in ("done", "error"):
            break
        time.sleep(0.1)
    assert job["status"] == "done", job
    return client.get(f"/api/jobs/{job_id}/file")


def _decode(raw: bytes) -> tuple[np.ndarray, int]:
    # Previews are always MP3, so decode with pedalboard.
    from pedalboard.io import AudioFile

    with AudioFile(io.BytesIO(raw)) as f:
        return f.read(f.frames), int(f.samplerate)


def _peak_hz(audio: np.ndarray, sr: int) -> float:
    mono = audio.mean(axis=0)
    middle = mono[len(mono) // 4 : len(mono) // 4 + sr * 2]
    spectrum = np.abs(np.fft.rfft(middle * np.hanning(len(middle))))
    return float(np.argmax(spectrum) * sr / len(middle))


def test_moods_endpoint_lists_four(client):
    moods = client.get("/api/moods").json()["moods"]
    assert [m["id"] for m in moods] == ["road_trip", "romantic", "sad_late_night", "chill_lofi"]


def test_blend_endpoint(client):
    r = client.post("/api/blend", json={"moods": [{"id": "romantic", "weight": 100}]})
    assert r.status_code == 200
    assert r.json()["params"]["speed"] == pytest.approx(0.94)


def test_blend_rejects_unknown_mood(client):
    r = client.post("/api/blend", json={"moods": [{"id": "polka", "weight": 50}]})
    assert r.status_code == 400


def test_render_unknown_track_is_404(client):
    r = client.post("/api/render", json={"track_id": "nope", "moods": [{"id": "romantic", "weight": 50}]})
    assert r.status_code == 404


def test_slowed_preview_is_longer_and_lower(client):
    track = _upload(client)
    # Dry settings so the tone's pitch is easy to measure.
    overrides = {"speed": 0.8, "reverb_wet": 0, "bass_db": 0, "lowpass_hz": 20000}
    r = _render(client, track, moods=[{"id": "romantic", "weight": 100}], overrides=overrides)
    audio, sr = _decode(r.content)

    assert audio.shape[1] / sr == pytest.approx(SECONDS / 0.8, rel=0.05)
    assert _peak_hz(audio, sr) == pytest.approx(TONE_HZ * 0.8, rel=0.02)


def test_keep_pitch_slows_without_lowering_pitch(client):
    track = _upload(client)
    overrides = {"speed": 0.8, "reverb_wet": 0, "bass_db": 0, "lowpass_hz": 20000, "keep_pitch": True}
    r = _render(client, track, moods=[{"id": "romantic", "weight": 100}], overrides=overrides)
    audio, sr = _decode(r.content)

    assert audio.shape[1] / sr == pytest.approx(SECONDS / 0.8, rel=0.05)
    assert _peak_hz(audio, sr) == pytest.approx(TONE_HZ, rel=0.02)


def test_reverb_adds_a_tail_and_output_never_clips(client):
    track = _upload(client)
    r = _render(client, track, moods=[{"id": "sad_late_night", "weight": 100}], overrides={"speed": 1.0})
    audio, sr = _decode(r.content)

    assert audio.shape[1] / sr > SECONDS + 1.0  # the reverb tail extends the song
    assert float(np.abs(audio).max()) <= 1.0


def test_export_uses_a_readable_download_name(client):
    track = _upload(client)
    payload = {
        "track_id": track,
        "moods": [{"id": "romantic", "weight": 60}, {"id": "chill_lofi", "weight": 40}],
        "format": "wav",
        "preview": False,
    }
    job_id = client.post("/api/render", json=payload).json()["job"]["id"]
    for _ in range(300):
        job = client.get(f"/api/jobs/{job_id}").json()["job"]
        if job["status"] in ("done", "error"):
            break
        time.sleep(0.1)
    assert job["status"] == "done", job
    assert job["download_name"] == "tone - Romantic + Chill Lo-fi.wav"

    r = client.get(f"/api/jobs/{job_id}/file", params={"download": "true"})
    assert r.status_code == 200
    assert "attachment" in r.headers["content-disposition"]
    assert r.content[:4] == b"RIFF"


def test_file_before_ready_is_409_or_404(client):
    assert client.get("/api/jobs/missing/file").status_code == 404
