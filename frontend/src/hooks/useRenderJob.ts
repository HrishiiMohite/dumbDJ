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

import { useCallback, useEffect, useRef, useState } from "react";
import { getJob, startRender, type Job, type RenderRequest } from "../api/client";

const POLL_MS = 500;

/** Starts a render and follows it until it finishes. */
export function useRenderJob() {
  const [job, setJob] = useState<Job | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [starting, setStarting] = useState(false);
  const timer = useRef<number | undefined>(undefined);
  // Each start gets a number, so an older render cannot overwrite a newer one.
  const run = useRef(0);

  const stop = useCallback(() => {
    run.current += 1;
    window.clearTimeout(timer.current);
  }, []);

  useEffect(() => stop, [stop]);

  const reset = useCallback(() => {
    stop();
    setJob(null);
    setError(null);
    setStarting(false);
  }, [stop]);

  const start = useCallback(
    async (request: RenderRequest) => {
      stop();
      const mine = run.current;
      setJob(null);
      setError(null);
      setStarting(true);
      try {
        let current = await startRender(request);
        if (run.current !== mine) return;
        setJob(current);
        setStarting(false);

        while (current.status === "queued" || current.status === "running") {
          await new Promise<void>((resolve) => {
            timer.current = window.setTimeout(resolve, POLL_MS);
          });
          if (run.current !== mine) return;
          current = await getJob(current.id);
          if (run.current !== mine) return;
          setJob(current);
        }
        if (current.status === "error") setError(current.error ?? "The render failed.");
      } catch (e) {
        if (run.current !== mine) return;
        setStarting(false);
        setError((e as Error).message);
      }
    },
    [stop]
  );

  const busy = starting || job?.status === "queued" || job?.status === "running";
  return { job, error, busy, start, reset };
}
