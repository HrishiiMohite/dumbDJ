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

import type { Mood } from "../api/client";

interface Props {
  moods: Mood[];
  weights: Record<string, number>;
  onChange: (id: string, weight: number) => void;
}

export default function MoodPicker({ moods, weights, onChange }: Props) {
  const total = Object.values(weights).reduce((sum, w) => sum + w, 0);

  return (
    <div className="moods">
      {moods.map((m) => {
        const weight = weights[m.id] ?? 0;
        const share = total > 0 ? Math.round((weight / total) * 100) : 0;
        return (
          <div key={m.id} className={`mood${weight > 0 ? " on" : ""}`}>
            <button
              type="button"
              className="mood-title"
              onClick={() => onChange(m.id, weight > 0 ? 0 : 100)}
              aria-pressed={weight > 0}
            >
              {m.name}
            </button>
            <p className="hint">{m.description}</p>
            <input
              type="range"
              min={0}
              max={100}
              step={5}
              value={weight}
              aria-label={`${m.name} amount`}
              onChange={(e) => onChange(m.id, Number(e.target.value))}
            />
            <span className="hint">{weight > 0 ? `${share}% of the blend` : "Off"}</span>
          </div>
        );
      })}
    </div>
  );
}
