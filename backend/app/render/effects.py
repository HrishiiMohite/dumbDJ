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

"""Turns a set of mood settings into sound: speed change, tone, reverb, limiter."""

import math

import numpy as np
from pedalboard import (
    HighShelfFilter,
    Limiter,
    LowpassFilter,
    LowShelfFilter,
    Pedalboard,
    Reverb,
    time_stretch,
)

from ..moods.blend import Params

# A cutoff at or above this is treated as "no low-pass filter".
_LOWPASS_OFF_HZ = 19500
_SPEED_EPSILON = 0.001
_GAIN_EPSILON = 0.05


def change_speed(audio: np.ndarray, sr: int, speed: float, keep_pitch: bool) -> np.ndarray:
    """Play faster or slower.

    With keep_pitch False the pitch moves with the speed, like a record or tape
    slowed down. That is the usual "slowed" sound. With keep_pitch True only the
    tempo changes.
    """
    if abs(speed - 1.0) < _SPEED_EPSILON:
        return audio
    semitones = 0.0 if keep_pitch else 12.0 * math.log2(speed)
    return time_stretch(
        audio,
        sr,
        stretch_factor=speed,
        pitch_shift_in_semitones=semitones,
        # Moving formants with the pitch gives the natural tape sound.
        preserve_formants=keep_pitch,
    )


def tail_seconds(params: Params) -> float:
    """How much silence to add at the end so the reverb can fade out."""
    if params.reverb_wet < 0.01:
        return 0.0
    return 1.5 + 5.0 * params.reverb_room


def apply_effects(audio: np.ndarray, sr: int, params: Params, keep_pitch: bool) -> np.ndarray:
    """Run the full chain on audio shaped (channels, samples) and return the result."""
    audio = change_speed(audio, sr, params.speed, keep_pitch)

    tail = int(tail_seconds(params) * sr)
    if tail:
        audio = np.concatenate([audio, np.zeros((audio.shape[0], tail), dtype=audio.dtype)], axis=1)

    chain = []
    if abs(params.bass_db) > _GAIN_EPSILON:
        chain.append(LowShelfFilter(cutoff_frequency_hz=120, gain_db=params.bass_db))
    if abs(params.treble_db) > _GAIN_EPSILON:
        chain.append(HighShelfFilter(cutoff_frequency_hz=6000, gain_db=params.treble_db))
    if params.lowpass_hz < _LOWPASS_OFF_HZ:
        chain.append(LowpassFilter(cutoff_frequency_hz=params.lowpass_hz))
    if params.reverb_wet >= 0.01:
        chain.append(
            Reverb(
                room_size=params.reverb_room,
                damping=params.reverb_damping,
                wet_level=params.reverb_wet,
                dry_level=1.0 - 0.5 * params.reverb_wet,
            )
        )
    # The limiter keeps bass boost and reverb from pushing the sound into distortion.
    chain.append(Limiter(threshold_db=-1.0))

    return Pedalboard(chain)(audio, sr)
