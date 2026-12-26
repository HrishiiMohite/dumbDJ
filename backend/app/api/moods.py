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

"""List the moods and blend several of them into one set of settings."""

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field

from ..moods import blend as moods

router = APIRouter()


class MoodWeight(BaseModel):
    id: str
    weight: float = Field(ge=0, le=100)


class BlendRequest(BaseModel):
    moods: list[MoodWeight] = Field(min_length=1)


def blend_request(items: list[MoodWeight]) -> moods.Params:
    """Blend the requested moods, turning bad input into a clear 400 error."""
    weights: dict[str, float] = {}
    for item in items:
        weights[item.id] = weights.get(item.id, 0) + item.weight
    try:
        return moods.blend(weights)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@router.get("/moods")
def list_moods() -> dict:
    return {
        "moods": [
            {"id": m.id, "name": m.name, "description": m.description, "params": m.params.to_dict()}
            for m in moods.load_moods().values()
        ]
    }


@router.post("/blend")
def blend_moods(body: BlendRequest) -> dict:
    return {"params": blend_request(body.moods).to_dict()}
