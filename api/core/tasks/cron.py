"""Cron scheduler for OCMO tasks (UTC, deduplicated job ids)."""

from __future__ import annotations

import logging
import time
from dataclasses import dataclass
from datetime import UTC, datetime
from typing import Any

from croniter import croniter

from .jobs_builtin import tasks_housekeeping
from .registry import BoundTask

logger = logging.getLogger(__name__)

# How late a tick may still be enqueued, e.g. after a worker restart. Must stay below the
# result TTL of cron tasks: the finished job is what rejects a duplicate of the same tick.
CRON_GRACE_SECONDS = 15 * 60


@dataclass(frozen=True)
class CronEntry:
    name: str
    task: BoundTask
    cron: str
    queue: str = "default"
    kwargs: dict[str, Any] | None = None


TASKS_HOUSEKEEPING_SCHEDULE_LABEL = "Every 6 hours (UTC)"

CRON_JOBS: list[CronEntry] = [
    CronEntry(
        name="tasks-housekeeping",
        task=tasks_housekeeping,
        cron="0 */6 * * *",
        queue="default",
    ),
]


def _due_tick(cron_expr: str, now: datetime) -> int | None:
    itr = croniter(cron_expr, now)
    prev = itr.get_prev(datetime)
    if (now - prev).total_seconds() > CRON_GRACE_SECONDS:
        return None
    return int(prev.timestamp())


def enqueue_due_cron_jobs(*, now: datetime | None = None) -> int:
    now = now or datetime.now(UTC)
    enqueued = 0
    for entry in CRON_JOBS:
        tick = _due_tick(entry.cron, now)
        if tick is None:
            continue
        job_id = f"cron-{entry.name}-{tick}"
        task = entry.task.using(queue=entry.queue, job_id=job_id)
        try:
            task(**(entry.kwargs or {}))
            enqueued += 1
        except Exception as exc:
            logger.debug("Cron job %s not enqueued (%s): %s", entry.name, job_id, exc)
    return enqueued


def run_cron_loop(*, poll_interval: float = 30.0) -> None:
    logger.info("OCMO cron loop started (poll=%ss)", poll_interval)
    while True:
        try:
            enqueue_due_cron_jobs()
        except Exception:
            logger.exception("Cron tick failed")
        time.sleep(poll_interval)
