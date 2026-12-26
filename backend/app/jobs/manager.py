# dumbDJ
# Copyright (C) 2026 HrishiMohite
#
# This program is free software: you can redistribute it and/or modify it
# under the terms of the GNU General Public License as published by the
# Free Software Foundation, either version 3 of the License, or (at your
# option) any later version.
#
# This program is distributed in the hope that it will be useful, but
# WITHOUT ANY WARRANTY; without even the implied warranty of
# MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE. See the GNU General
# Public License for more details.
#
# You should have received a copy of the GNU General Public License along
# with this program. If not, see <https://www.gnu.org/licenses/>.

"""Runs slow audio work in the background, one job at a time.

Jobs live in memory. If the server restarts, running jobs are gone, which is
fine for a tool that runs on your own computer.
"""

import logging
import threading
import uuid
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass
from pathlib import Path
from typing import Callable

log = logging.getLogger("dumbdj.jobs")

# Audio work uses the whole machine, so renders run one after another. Downloads
# wait on the network, so they get their own line and never hold up a preview.
_executors = {
    "render": ThreadPoolExecutor(max_workers=1, thread_name_prefix="dumbdj-render"),
    "download": ThreadPoolExecutor(max_workers=1, thread_name_prefix="dumbdj-download"),
}
_lock = threading.Lock()
_jobs: dict[str, "Job"] = {}
_MAX_KEPT = 50


@dataclass
class Job:
    id: str
    status: str = "queued"  # queued, running, done or error
    stage: str = "Waiting"
    error: str | None = None
    out_path: Path | None = None
    result: dict | None = None
    download_name: str = "output"
    media_type: str = "application/octet-stream"

    def public(self) -> dict:
        return {
            "id": self.id,
            "status": self.status,
            "stage": self.stage,
            "error": self.error,
            "download_name": self.download_name,
            "result": self.result,
        }


# The work function gets a callback for reporting its stage. It returns either the
# output file (renders) or a small dictionary of results (downloads).
Work = Callable[[Callable[[str], None]], Path | dict]


def submit(
    work: Work,
    download_name: str,
    media_type: str,
    job_id: str | None = None,
    lane: str = "render",
) -> Job:
    job = Job(id=job_id or uuid.uuid4().hex, download_name=download_name, media_type=media_type)
    with _lock:
        _jobs[job.id] = job
        _prune()
    _executors[lane].submit(_run, job, work)
    return job


def get(job_id: str) -> Job | None:
    with _lock:
        return _jobs.get(job_id)


def _run(job: Job, work: Work) -> None:
    def set_stage(text: str) -> None:
        job.stage = text

    job.status = "running"
    try:
        outcome = work(set_stage)
        if isinstance(outcome, Path):
            job.out_path = outcome
        else:
            job.result = outcome
        job.stage = "Done"
        job.status = "done"
    except Exception as exc:  # noqa: BLE001 - any failure must reach the user
        log.exception("Job %s failed", job.id)
        job.error = str(exc) or exc.__class__.__name__
        job.status = "error"


def _prune() -> None:
    """Forget the oldest finished jobs so the list does not grow forever."""
    if len(_jobs) <= _MAX_KEPT:
        return
    finished = [j for j in _jobs.values() if j.status in ("done", "error")]
    for job in finished[: len(_jobs) - _MAX_KEPT]:
        _jobs.pop(job.id, None)
