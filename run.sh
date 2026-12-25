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

# Starts the local server and the web page together. Stop both with Ctrl+C.
set -euo pipefail
cd "$(dirname "$0")"

[ -x backend/.venv/bin/python ] || { echo "Run ./setup.sh first." >&2; exit 1; }
[ -d frontend/node_modules ] || { echo "Run ./setup.sh first." >&2; exit 1; }

# Stop the server when this script exits, whether by Ctrl+C or by an error.
cleanup() {
  if [ -n "${SERVER_PID:-}" ]; then
    kill "$SERVER_PID" 2>/dev/null || true
  fi
}
trap cleanup EXIT INT TERM

echo "Starting the local server on http://127.0.0.1:8000"
(cd backend && .venv/bin/python -m uvicorn app.main:app --host 127.0.0.1 --port 8000) &
SERVER_PID=$!

echo "Starting the web page. Open http://127.0.0.1:5173"
cd frontend
npm run dev
