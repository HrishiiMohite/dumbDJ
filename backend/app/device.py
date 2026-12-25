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

"""Hardware detection.

Stage 1 only looks at the machine, without importing any machine-learning
library. Later stages use the result to pick where vocal separation runs.
"""

import platform
import shutil


def detect_device() -> dict:
    """Return the best available compute device for heavy audio work."""
    system = platform.system()
    machine = platform.machine().lower()

    if system == "Darwin" and machine in ("arm64", "aarch64"):
        return {"device": "apple", "label": "Apple silicon GPU"}

    if shutil.which("nvidia-smi"):
        return {"device": "cuda", "label": "NVIDIA GPU"}

    return {"device": "cpu", "label": "CPU only"}
