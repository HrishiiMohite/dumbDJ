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

import { useEffect, useRef, useState } from "react";
import { getTracks, uploadTracks, type Track } from "../api/client";

function formatSize(bytes: number): string {
  if (bytes < 1024 * 1024) return `${Math.max(1, Math.round(bytes / 1024))} KB`;
  return `${(bytes / (1024 * 1024)).toFixed(1)} MB`;
}

export default function SingleSong() {
  const [tracks, setTracks] = useState<Track[]>([]);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [dragging, setDragging] = useState(false);
  const input = useRef<HTMLInputElement>(null);

  useEffect(() => {
    getTracks()
      .then(setTracks)
      .catch((e: Error) => setError(e.message));
  }, []);

  async function send(files: File[]) {
    if (files.length === 0) return;
    setBusy(true);
    setError(null);
    try {
      const saved = await uploadTracks(files);
      setTracks((prev) => [...saved, ...prev]);
    } catch (e) {
      setError((e as Error).message);
    } finally {
      setBusy(false);
    }
  }

  return (
    <section>
      <div
        className={`dropzone${dragging ? " dragging" : ""}`}
        onClick={() => input.current?.click()}
        onDragOver={(e) => {
          e.preventDefault();
          setDragging(true);
        }}
        onDragLeave={() => setDragging(false)}
        onDrop={(e) => {
          e.preventDefault();
          setDragging(false);
          send(Array.from(e.dataTransfer.files));
        }}
      >
        <p>{busy ? "Uploading…" : "Drop songs here, or click to choose"}</p>
        <p className="hint">MP3, WAV, FLAC, M4A, AAC or OGG</p>
        <input
          ref={input}
          type="file"
          multiple
          accept=".mp3,.wav,.flac,.m4a,.aac,.ogg,audio/*"
          hidden
          onChange={(e) => {
            send(Array.from(e.target.files ?? []));
            e.target.value = "";
          }}
        />
      </div>

      {error && <p className="error">{error}</p>}

      <h2>Your songs</h2>
      {tracks.length === 0 ? (
        <p className="hint">Nothing uploaded yet.</p>
      ) : (
        <ul className="tracks">
          {tracks.map((t) => (
            <li key={t.id}>
              <span>{t.name}</span>
              <span className="hint">{formatSize(t.size_bytes)}</span>
            </li>
          ))}
        </ul>
      )}
    </section>
  );
}
