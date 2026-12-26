#!/usr/bin/env bash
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

# One-command install for macOS and Linux. Run it from the repo root: ./setup.sh
set -euo pipefail
cd "$(dirname "$0")"

say() { printf '\n==> %s\n' "$1"; }
fail() { printf '\nERROR: %s\n' "$1" >&2; exit 1; }

# --- Python 3.10 or newer ---------------------------------------------------
PY=""
for candidate in python3.12 python3.11 python3.10 python3; do
  if command -v "$candidate" >/dev/null 2>&1; then
    if "$candidate" -c 'import sys; sys.exit(0 if sys.version_info >= (3, 10) else 1)'; then
      PY="$candidate"
      break
    fi
  fi
done
[ -n "$PY" ] || fail "Python 3.10 or newer is required. On a Mac: brew install python@3.12"
say "Using $($PY --version)"

# --- Node 18 or newer -------------------------------------------------------
command -v node >/dev/null 2>&1 || fail "Node.js is required. On a Mac: brew install node"
NODE_MAJOR="$(node -p 'process.versions.node.split(".")[0]')"
[ "$NODE_MAJOR" -ge 18 ] || fail "Node 18 or newer is required (found $(node --version))."
say "Using Node $(node --version)"

# --- JavaScript runtime for YouTube downloads (optional) --------------------
# yt-dlp needs Deno 2.3+, Bun 1.2.11+ or Node 22+. Missing is fine: only the
# YouTube box is affected, so this warns instead of stopping.
if [ "$NODE_MAJOR" -ge 22 ] || command -v deno >/dev/null 2>&1 || command -v bun >/dev/null 2>&1; then
  say "YouTube downloads: a JavaScript runtime was found"
else
  printf '\nNOTE: YouTube downloads need Node 22 or newer, Deno or Bun.\n' >&2
  printf '      Everything else works without it. On a Mac: brew install deno\n' >&2
fi

# --- FFmpeg (reads your songs) ----------------------------------------------
command -v ffmpeg >/dev/null 2>&1 || fail "FFmpeg is required. On a Mac: brew install ffmpeg"
say "FFmpeg found"

# --- Backend ----------------------------------------------------------------
say "Setting up the backend"
if [ ! -d backend/.venv ]; then
  "$PY" -m venv backend/.venv
fi
backend/.venv/bin/python -m pip install --upgrade pip >/dev/null
backend/.venv/bin/python -m pip install -r backend/requirements.txt

# --- Frontend ---------------------------------------------------------------
say "Setting up the web page"
(cd frontend && npm install)

say "Done. Start the app with: ./run.sh"
