/*
 * dumbDJ
 * Copyright (C) 2026 HrishiMohite
 *
 * This program is free software: you can redistribute it and/or modify it
 * under the terms of the GNU General Public License as published by the
 * Free Software Foundation, either version 3 of the License, or (at your
 * option) any later version.
 *
 * This program is distributed in the hope that it will be useful, but
 * WITHOUT ANY WARRANTY; without even the implied warranty of
 * MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE. See the GNU General
 * Public License for more details.
 *
 * You should have received a copy of the GNU General Public License along
 * with this program. If not, see <https://www.gnu.org/licenses/>.
 */

import type { Track } from "../api/client";

function formatSize(bytes: number): string {
  if (bytes < 1024 * 1024) return `${Math.max(1, Math.round(bytes / 1024))} KB`;
  return `${(bytes / (1024 * 1024)).toFixed(1)} MB`;
}

interface Props {
  tracks: Track[];
  selectedId: string | null;
  onSelect: (id: string) => void;
}

export default function TrackList({ tracks, selectedId, onSelect }: Props) {
  if (tracks.length === 0) return <p className="hint">Nothing uploaded yet.</p>;

  return (
    <ul className="tracks">
      {tracks.map((t) => (
        <li key={t.id}>
          <label className={t.id === selectedId ? "selected" : ""}>
            <input
              type="radio"
              name="track"
              checked={t.id === selectedId}
              onChange={() => onSelect(t.id)}
            />
            <span className="track-name">{t.name}</span>
            <span className="hint">{formatSize(t.size_bytes)}</span>
          </label>
        </li>
      ))}
    </ul>
  );
}
