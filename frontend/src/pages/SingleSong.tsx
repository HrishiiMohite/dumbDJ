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
  blendMoods,
  getMoods,
  getTracks,
  startRender,
  uploadTracks,
  type Mood,
  type RenderRequest,
  type Track,
} from "../api/client";
import Controls, { type ControlValues } from "../components/Controls";
import MoodPicker from "../components/MoodPicker";
import RenderPanel from "../components/RenderPanel";
import TrackList from "../components/TrackList";
import UploadBox from "../components/UploadBox";
import YouTubeBox from "../components/YouTubeBox";
import { useJob } from "../hooks/useJob";

const BLEND_DELAY_MS = 200;

export default function SingleSong() {
  const [tracks, setTracks] = useState<Track[]>([]);
  const [selectedId, setSelectedId] = useState<string | null>(null);
  const [uploading, setUploading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const [moods, setMoods] = useState<Mood[]>([]);
  const [weights, setWeights] = useState<Record<string, number>>({});
  const [values, setValues] = useState<ControlValues | null>(null);

  const preview = useJob();
  const exported = useJob();

  useEffect(() => {
    getTracks()
      .then((list) => {
        setTracks(list);
        if (list.length > 0) setSelectedId(list[0].id);
      })
      .catch((e: Error) => setError(e.message));
    getMoods()
      .then(setMoods)
      .catch((e: Error) => setError(e.message));
  }, []);

  // Whenever the mood mix changes, ask the server for the blended settings
  // and move the sliders there. The user can then adjust them by hand.
  useEffect(() => {
    const active = Object.entries(weights)
      .filter(([, weight]) => weight > 0)
      .map(([id, weight]) => ({ id, weight }));
    if (active.length === 0) {
      setValues(null);
      return;
    }
    let stale = false;
    const timer = window.setTimeout(() => {
      blendMoods(active)
        .then((p) => {
          if (stale) return;
          setError(null);
          setValues((prev) => ({
            speed: p.speed,
            reverb_wet: p.reverb_wet,
            bass_db: Math.round(p.bass_db * 2) / 2,
            lowpass_hz: p.lowpass_hz,
            keep_pitch: prev?.keep_pitch ?? false,
          }));
        })
        .catch((e: Error) => {
          if (!stale) setError(e.message);
        });
    }, BLEND_DELAY_MS);
    return () => {
      stale = true;
      window.clearTimeout(timer);
    };
  }, [weights]);

  async function upload(files: File[]) {
    if (files.length === 0) return;
    setUploading(true);
    setError(null);
    try {
      addTracks(await uploadTracks(files));
    } catch (e) {
      setError((e as Error).message);
    } finally {
      setUploading(false);
    }
  }

  function addTracks(saved: Track[]) {
    if (saved.length === 0) return;
    setTracks((prev) => [...saved, ...prev]);
    select(saved[0].id);
  }

  function select(id: string) {
    setSelectedId(id);
    preview.reset();
    exported.reset();
  }

  function buildRequest(isPreview: boolean, format: "mp3" | "wav"): RenderRequest | null {
    if (!selectedId || !values) return null;
    const active = Object.entries(weights)
      .filter(([, weight]) => weight > 0)
      .map(([id, weight]) => ({ id, weight }));
    return {
      track_id: selectedId,
      moods: active,
      overrides: {
        speed: values.speed,
        reverb_wet: values.reverb_wet,
        bass_db: values.bass_db,
        lowpass_hz: values.lowpass_hz,
        keep_pitch: values.keep_pitch,
      },
      preview: isPreview,
      format,
    };
  }

  function startPreview() {
    const request = buildRequest(true, "mp3");
    if (request) preview.start(() => startRender(request));
  }

  function startExport(format: "mp3" | "wav") {
    const request = buildRequest(false, format);
    if (request) exported.start(() => startRender(request));
  }

  return (
    <section>
      <UploadBox busy={uploading} onFiles={upload} />
      <YouTubeBox onTrack={(track) => addTracks([track])} />
      {error && <p className="error">{error}</p>}

      <h2>Your songs</h2>
      <TrackList tracks={tracks} selectedId={selectedId} onSelect={select} />

      {selectedId && (
        <>
          <h2>Choose a mood</h2>
          <p className="hint">
            Pick one, or mix several. The amounts set how strongly each mood shapes the sound.
          </p>
          <MoodPicker
            moods={moods}
            weights={weights}
            onChange={(id, weight) => setWeights((prev) => ({ ...prev, [id]: weight }))}
          />

          <h2>Fine-tune</h2>
          {!values && <p className="hint">Choose a mood to set the sliders.</p>}
          <Controls
            values={
              values ?? { speed: 1, reverb_wet: 0, bass_db: 0, lowpass_hz: 20000, keep_pitch: false }
            }
            disabled={!values}
            onChange={setValues}
          />

          <h2>Listen and export</h2>
          <RenderPanel
            ready={values !== null}
            preview={preview}
            exported={exported}
            onPreview={startPreview}
            onExport={startExport}
          />
        </>
      )}
    </section>
  );
}
