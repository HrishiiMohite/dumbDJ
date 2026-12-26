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

export interface ControlValues {
  speed: number; // 1.0 is the original speed
  reverb_wet: number; // 0 to 1
  bass_db: number; // -12 to 12
  lowpass_hz: number; // 1000 to 20000
  keep_pitch: boolean;
}

interface Props {
  values: ControlValues;
  disabled: boolean;
  onChange: (values: ControlValues) => void;
}

const MIN_HZ = 1000;
const MAX_HZ = 20000;

// The tone slider is logarithmic, because we hear frequency in ratios.
const hzToPosition = (hz: number) => (100 * Math.log(hz / MIN_HZ)) / Math.log(MAX_HZ / MIN_HZ);
const positionToHz = (pos: number) => MIN_HZ * Math.pow(MAX_HZ / MIN_HZ, pos / 100);

export default function Controls({ values, disabled, onChange }: Props) {
  const set = (patch: Partial<ControlValues>) => onChange({ ...values, ...patch });
  const toneLabel = values.lowpass_hz >= 19500 ? "Full" : `${Math.round(values.lowpass_hz)} Hz`;

  return (
    <div className="controls">
      <label>
        <span>Speed</span>
        <input
          type="range"
          min={50}
          max={150}
          step={1}
          disabled={disabled}
          value={Math.round(values.speed * 100)}
          onChange={(e) => set({ speed: Number(e.target.value) / 100 })}
        />
        <output>{Math.round(values.speed * 100)}%</output>
      </label>

      <label>
        <span>Reverb</span>
        <input
          type="range"
          min={0}
          max={100}
          step={1}
          disabled={disabled}
          value={Math.round(values.reverb_wet * 100)}
          onChange={(e) => set({ reverb_wet: Number(e.target.value) / 100 })}
        />
        <output>{Math.round(values.reverb_wet * 100)}%</output>
      </label>

      <label>
        <span>Bass</span>
        <input
          type="range"
          min={-12}
          max={12}
          step={0.5}
          disabled={disabled}
          value={values.bass_db}
          onChange={(e) => set({ bass_db: Number(e.target.value) })}
        />
        <output>
          {values.bass_db > 0 ? "+" : ""}
          {values.bass_db} dB
        </output>
      </label>

      <label>
        <span>Brightness</span>
        <input
          type="range"
          min={0}
          max={100}
          step={1}
          disabled={disabled}
          value={Math.round(hzToPosition(values.lowpass_hz))}
          onChange={(e) => set({ lowpass_hz: positionToHz(Number(e.target.value)) })}
        />
        <output>{toneLabel}</output>
      </label>

      <label className="check">
        <input
          type="checkbox"
          disabled={disabled}
          checked={values.keep_pitch}
          onChange={(e) => set({ keep_pitch: e.target.checked })}
        />
        <span>Keep the original pitch (change tempo only)</span>
      </label>
    </div>
  );
}
