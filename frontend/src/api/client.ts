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

export interface Health {
  status: string;
  app: string;
  version: string;
  device: "apple" | "cuda" | "cpu";
  label: string;
}

export interface Track {
  id: string;
  name: string;
  size_bytes: number;
  created_at: string;
}

export interface MoodParams {
  speed: number;
  reverb_room: number;
  reverb_damping: number;
  reverb_wet: number;
  bass_db: number;
  treble_db: number;
  lowpass_hz: number;
}

export interface Mood {
  id: string;
  name: string;
  description: string;
  params: MoodParams;
}

export interface MoodWeight {
  id: string;
  weight: number;
}

export interface Overrides {
  speed?: number;
  reverb_wet?: number;
  bass_db?: number;
  lowpass_hz?: number;
  keep_pitch: boolean;
}

export interface RenderRequest {
  track_id: string;
  moods: MoodWeight[];
  overrides: Overrides;
  preview: boolean;
  format: "mp3" | "wav";
}

export interface Job {
  id: string;
  status: "queued" | "running" | "done" | "error";
  stage: string;
  error: string | null;
  download_name: string;
  result?: YoutubeResult | null;
}

export interface YoutubeResult {
  track: Track;
  title: string;
  duration_seconds: number;
  bitrate_kbps: number | null;
  codec: string | null;
}

export interface YoutubeStatus {
  installed: boolean;
  js_runtime: boolean;
  max_minutes: number;
}

async function readError(res: Response): Promise<string> {
  try {
    const body = await res.json();
    if (typeof body.detail === "string") return body.detail;
  } catch {
    // The response was not JSON; fall through to the generic message.
  }
  return `Request failed (${res.status})`;
}

async function request<T>(url: string, init?: RequestInit): Promise<T> {
  const res = await fetch(url, init);
  if (!res.ok) throw new Error(await readError(res));
  return res.json();
}

function postJson<T>(url: string, body: unknown): Promise<T> {
  return request<T>(url, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(body),
  });
}

export const getHealth = () => request<Health>("/api/health");

export async function getTracks(): Promise<Track[]> {
  return (await request<{ tracks: Track[] }>("/api/tracks")).tracks;
}

export async function uploadTracks(files: File[]): Promise<Track[]> {
  const form = new FormData();
  files.forEach((f) => form.append("files", f));
  return (await request<{ tracks: Track[] }>("/api/upload", { method: "POST", body: form })).tracks;
}

export async function getMoods(): Promise<Mood[]> {
  return (await request<{ moods: Mood[] }>("/api/moods")).moods;
}

export async function blendMoods(moods: MoodWeight[]): Promise<MoodParams> {
  return (await postJson<{ params: MoodParams }>("/api/blend", { moods })).params;
}

export async function startRender(body: RenderRequest): Promise<Job> {
  return (await postJson<{ job: Job }>("/api/render", body)).job;
}

export async function getJob(id: string): Promise<Job> {
  return (await request<{ job: Job }>(`/api/jobs/${id}`)).job;
}

export function jobFileUrl(id: string, download = false): string {
  return `/api/jobs/${id}/file${download ? "?download=true" : ""}`;
}

export const getYoutubeStatus = () => request<YoutubeStatus>("/api/youtube/status");

export async function startYoutubeDownload(url: string, rightsConfirmed: boolean): Promise<Job> {
  return (
    await postJson<{ job: Job }>("/api/youtube/download", {
      url,
      rights_confirmed: rightsConfirmed,
    })
  ).job;
}
