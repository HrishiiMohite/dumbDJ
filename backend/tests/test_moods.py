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

import pytest

from app.moods.blend import blend, load_moods


def test_four_moods_in_screen_order():
    assert list(load_moods()) == ["road_trip", "romantic", "sad_late_night", "chill_lofi"]


def _same(a, b):
    """Compare two sets of settings, allowing for tiny floating-point rounding."""
    assert a.to_dict() == pytest.approx(b.to_dict())


def test_single_mood_returns_its_own_values():
    moods = load_moods()
    _same(blend({"romantic": 100}), moods["romantic"].params)


def test_weights_need_not_add_up_to_100():
    _same(blend({"romantic": 1}), blend({"romantic": 80}))


def test_equal_blend_is_the_average():
    moods = load_moods()
    mixed = blend({"road_trip": 50, "sad_late_night": 50})
    expected_speed = (moods["road_trip"].params.speed + moods["sad_late_night"].params.speed) / 2
    assert mixed.speed == pytest.approx(expected_speed)


def test_lowpass_cutoff_is_averaged_on_a_log_scale():
    # Halfway between 5000 Hz and 20000 Hz by ear is 10000 Hz, not 12500 Hz.
    mixed = blend({"sad_late_night": 50, "road_trip": 50})
    assert mixed.lowpass_hz == pytest.approx(10000, rel=0.001)


def test_zero_weights_are_ignored():
    _same(blend({"romantic": 100, "road_trip": 0}), blend({"romantic": 100}))


def test_nothing_selected_is_an_error():
    with pytest.raises(ValueError):
        blend({"romantic": 0})


def test_unknown_mood_is_an_error():
    with pytest.raises(ValueError):
        blend({"polka": 50})
