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

"""Decode a song, apply a mood and write the result."""

import shutil
import subprocess
from pathlib import Path
from typing import Callable

import numpy as np
from pedalboard.io import AudioFile

from .. import config
from ..moods.blend import Params
from .effects import apply_effects

PREVIEW_SECONDS = 30
_FADE_SECONDS = 0.01


def _decode_to_wav(src: Path, dst: Path) -> None:
    """Convert any supported file to 44.1 kHz stereo WAV with FFmpeg."""
    if shutil.which("ffmpeg") is None:
        raise RuntimeError("FFmpeg is not installed. On a Mac: brew install ffmpeg")
    dst.parent.mkdir(parents=True, exist_ok=True)
    tmp = dst.with_suffix(".part.wav")
    result = subprocess.run(
        [
            "ffmpeg", "-v", "error", "-y", "-i", str(src),
            "-vn", "-ac", "2", "-ar", "44100", "-c:a", "pcm_f32le", str(tmp),
        ],
        capture_output=True,
        text=True,
    )
    if result.returncode != 0:
        tmp.unlink(missing_ok=True)
        detail = (result.stderr or "").strip().splitlines()[-1:] or ["unknown error"]
        raise RuntimeError(f"Could not read this audio file ({detail[0]})")
    tmp.replace(dst)


def decoded_path(track_id: str, src: Path) -> Path:
    """Return the cached WAV for a track, creating it on first use."""
    wav = config.CACHE_DIR / "decoded" / f"{track_id}.wav"
    if not wav.exists():
        _decode_to_wav(src, wav)
    return wav


def _read(wav: Path, preview: bool) -> tuple[np.ndarray, int]:
    with AudioFile(str(wav)) as f:
        sr = int(f.samplerate)
        frames = f.frames
        window = PREVIEW_SECONDS * sr
        if preview and frames > window:
            # Start 30% into the song to skip quiet intros, but always fill the window.
            start = min(int(frames * 0.3), frames - window)
            f.seek(start)
            return f.read(window), sr
        return f.read(frames), sr


def _fade(audio: np.ndarray, sr: int) -> np.ndarray:
    """A very short fade-in so a preview cut mid-song does not click."""
    n = min(int(_FADE_SECONDS * sr), audio.shape[1])
    if n:
        audio[:, :n] *= np.linspace(0.0, 1.0, n, dtype=audio.dtype)
    return audio


def _write(path: Path, audio: np.ndarray, sr: int, fmt: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    channels = audio.shape[0]
    if fmt == "wav":
        with AudioFile(str(path), "w", sr, channels, bit_depth=16) as out:
            out.write(audio)
    else:
        with AudioFile(str(path), "w", sr, channels, quality=192) as out:
            out.write(audio)


def render(
    track_id: str,
    src: Path,
    params: Params,
    keep_pitch: bool,
    fmt: str,
    preview: bool,
    out_path: Path,
    set_stage: Callable[[str], None],
) -> Path:
    """Run the whole pipeline and return the finished file's path."""
    set_stage("Reading the song")
    wav = decoded_path(track_id, src)
    audio, sr = _read(wav, preview)

    set_stage("Applying the mood")
    audio = apply_effects(audio, sr, params, keep_pitch)
    if preview:
        audio = _fade(audio, sr)

    set_stage("Saving")
    _write(out_path, audio, sr, fmt)
    return out_path
