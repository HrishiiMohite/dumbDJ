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

import { useState } from "react";
import { jobFileUrl, type Job } from "../api/client";

interface RenderState {
  job: Job | null;
  error: string | null;
  busy: boolean;
}

interface Props {
  ready: boolean;
  preview: RenderState;
  exported: RenderState;
  onPreview: () => void;
  onExport: (format: "mp3" | "wav") => void;
}

function Status({ state }: { state: RenderState }) {
  if (state.error) return <p className="error">{state.error}</p>;
  if (state.busy) return <p className="hint">{state.job?.stage ?? "Starting"}…</p>;
  return null;
}

export default function RenderPanel({ ready, preview, exported, onPreview, onExport }: Props) {
  const [format, setFormat] = useState<"mp3" | "wav">("mp3");
  const anyBusy = preview.busy || exported.busy;

  return (
    <div className="render">
      <div className="row">
        <button type="button" disabled={!ready || anyBusy} onClick={onPreview}>
          Preview 30 seconds
        </button>
        <span className="spacer" />
        <select
          aria-label="Export format"
          value={format}
          onChange={(e) => setFormat(e.target.value as "mp3" | "wav")}
        >
          <option value="mp3">MP3</option>
          <option value="wav">WAV (largest, best quality)</option>
        </select>
        <button type="button" disabled={!ready || anyBusy} onClick={() => onExport(format)}>
          Export full song
        </button>
      </div>

      <Status state={preview} />
      {preview.job?.status === "done" && (
        <audio key={preview.job.id} controls autoPlay src={jobFileUrl(preview.job.id)} />
      )}

      <Status state={exported} />
      {exported.job?.status === "done" && (
        <p>
          Your file is ready:{" "}
          <a href={jobFileUrl(exported.job.id, true)} download>
            {exported.job.download_name}
          </a>
        </p>
      )}
    </div>
  );
}
