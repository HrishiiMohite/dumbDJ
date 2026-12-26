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

import { useEffect, useState } from "react";
import {
  getYoutubeStatus,
  startYoutubeDownload,
  type Track,
  type YoutubeStatus,
} from "../api/client";
import { useJob } from "../hooks/useJob";

interface Props {
  onTrack: (track: Track) => void;
}

export default function YouTubeBox({ onTrack }: Props) {
  const [status, setStatus] = useState<YoutubeStatus | null>(null);
  const [url, setUrl] = useState("");
  const [rights, setRights] = useState(false);
  const [done, setDone] = useState<string | null>(null);
  const download = useJob();

  useEffect(() => {
    getYoutubeStatus()
      .then(setStatus)
      .catch(() => setStatus(null));
  }, []);

  // When the download finishes, add the new song to the list once.
  const finished = download.job?.status === "done" ? download.job : null;
  useEffect(() => {
    if (!finished?.result) return;
    onTrack(finished.result.track);
    const { title, codec, bitrate_kbps } = finished.result;
    const quality = [codec?.toUpperCase(), bitrate_kbps ? `${bitrate_kbps} kbps` : null]
      .filter(Boolean)
      .join(", ");
    setDone(`Added “${title}”${quality ? ` (${quality})` : ""}.`);
    setUrl("");
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [finished?.id]);

  function submit() {
    setDone(null);
    download.start(() => startYoutubeDownload(url.trim(), rights));
  }

  const unavailable = status !== null && !status.installed;
  const canSubmit = url.trim() !== "" && rights && !download.busy && !unavailable;

  return (
    <div className="youtube">
      <h3>Get audio from YouTube</h3>
      <div className="row">
        <input
          type="url"
          aria-label="YouTube link"
          placeholder="Paste a YouTube link"
          value={url}
          onChange={(e) => setUrl(e.target.value)}
          onKeyDown={(e) => e.key === "Enter" && canSubmit && submit()}
        />
        <button type="button" disabled={!canSubmit} onClick={submit}>
          {download.busy ? "Downloading…" : "Download audio"}
        </button>
      </div>
      <label className="check">
        <input type="checkbox" checked={rights} onChange={(e) => setRights(e.target.checked)} />
        I own this audio or have permission to use it
      </label>
      <p className="hint">
        Saves the best audio YouTube offers, untouched. It is already compressed, so it can not
        sound better than the original upload.
      </p>
      {download.busy && <p className="hint">{download.job?.stage ?? "Starting"}…</p>}
      {download.error && <p className="error">{download.error}</p>}
      {done && !download.busy && !download.error && <p className="hint">{done}</p>}
      {unavailable && (
        <p className="error">
          The downloader is not installed. Run setup.sh again, then restart the app.
        </p>
      )}
      {status?.installed && !status.js_runtime && (
        <p className="error">
          YouTube downloads need Node 22 or newer, Deno or Bun. Install one, then restart the app.
        </p>
      )}
    </div>
  );
}
