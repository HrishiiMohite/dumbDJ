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

import { useRef, useState } from "react";

interface Props {
  busy: boolean;
  onFiles: (files: File[]) => void;
}

export default function UploadBox({ busy, onFiles }: Props) {
  const [dragging, setDragging] = useState(false);
  const input = useRef<HTMLInputElement>(null);

  return (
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
        onFiles(Array.from(e.dataTransfer.files));
      }}
    >
      <p>{busy ? "Uploading…" : "Drop songs here, or click to choose"}</p>
      <p className="hint">MP3, WAV, FLAC, M4A, AAC, OGG, OPUS or WEBM</p>
      <input
        ref={input}
        type="file"
        multiple
        accept=".mp3,.wav,.flac,.m4a,.aac,.ogg,.opus,.webm,audio/*"
        hidden
        onChange={(e) => {
          onFiles(Array.from(e.target.files ?? []));
          e.target.value = "";
        }}
      />
    </div>
  );
}
