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

"""Load mood presets and blend several moods into one set of settings."""

import math
from dataclasses import asdict, dataclass
from functools import lru_cache
from pathlib import Path

import yaml

PRESET_DIR = Path(__file__).resolve().parent / "presets"

_REQUIRED = ("id", "name", "description", "speed", "reverb", "bass_db", "treble_db", "lowpass_hz")


@dataclass(frozen=True)
class Params:
    """The settings the audio renderer understands."""

    speed: float
    reverb_room: float
    reverb_damping: float
    reverb_wet: float
    bass_db: float
    treble_db: float
    lowpass_hz: float

    def to_dict(self) -> dict:
        return asdict(self)


@dataclass(frozen=True)
class Mood:
    id: str
    name: str
    description: str
    params: Params


@lru_cache(maxsize=1)
def load_moods() -> dict[str, Mood]:
    """Read every preset file once. Moods come back sorted by their optional `order` field."""
    files = []
    for path in PRESET_DIR.glob("*.yaml"):
        data = yaml.safe_load(path.read_text(encoding="utf-8"))
        missing = [key for key in _REQUIRED if key not in data]
        if missing:
            raise ValueError(f"{path.name} is missing: {', '.join(missing)}")
        files.append((data.get("order", 100), path.name, data))

    moods: dict[str, Mood] = {}
    for _order, _name, data in sorted(files, key=lambda item: item[:2]):
        reverb = data["reverb"]
        moods[data["id"]] = Mood(
            id=data["id"],
            name=data["name"],
            description=data["description"],
            params=Params(
                speed=float(data["speed"]),
                reverb_room=float(reverb["room_size"]),
                reverb_damping=float(reverb["damping"]),
                reverb_wet=float(reverb["wet_level"]),
                bass_db=float(data["bass_db"]),
                treble_db=float(data["treble_db"]),
                lowpass_hz=float(data["lowpass_hz"]),
            ),
        )
    return moods


def blend(weights: dict[str, float]) -> Params:
    """Blend moods by weight. Weights do not need to add up to 100.

    Every value uses the weighted average, except the low-pass cutoff, which is
    averaged on a log scale because we hear frequency in ratios.
    """
    moods = load_moods()
    chosen = {mood_id: w for mood_id, w in weights.items() if w > 0}
    if not chosen:
        raise ValueError("Choose at least one mood with a weight above zero.")
    unknown = [mood_id for mood_id in chosen if mood_id not in moods]
    if unknown:
        raise ValueError(f"Unknown mood: {', '.join(unknown)}")

    total = sum(chosen.values())
    share = {mood_id: w / total for mood_id, w in chosen.items()}

    def avg(field: str) -> float:
        return sum(share[m] * getattr(moods[m].params, field) for m in share)

    cutoff = 2 ** sum(share[m] * math.log2(moods[m].params.lowpass_hz) for m in share)

    return Params(
        speed=avg("speed"),
        reverb_room=avg("reverb_room"),
        reverb_damping=avg("reverb_damping"),
        reverb_wet=avg("reverb_wet"),
        bass_db=avg("bass_db"),
        treble_db=avg("treble_db"),
        lowpass_hz=cutoff,
    )
