"""Platform RQ task definitions (housekeeping, sandbox worker)."""

from __future__ import annotations

import logging
import time
from typing import cast

from django.conf import settings

from .registry import ocmo_task

logger = logging.getLogger(__name__)


def _present_transformation(args: tuple, kwargs: dict) -> dict:
    """Admin UI view of a sandbox job: script length instead of the script."""
    body, config, context = (*args, None, {}, {})[:3]
    return {
        "body_length": len(body) if isinstance(body, str) else None,
        "config": config,
        "context": context,
        "timeout": kwargs.get("timeout"),
        "memory_mb": kwargs.get("memory_mb"),
    }


# on_commit=False: enqueued from the long-lived cron thread, where on_commit would open a DB connection.
@ocmo_task(
    name="tasks_housekeeping",
    task_type="System",
    timeout=600,
    result_ttl=3600,  # deduplicates cron ticks, see cron.CRON_GRACE_SECONDS
    on_commit=False,
)
def tasks_housekeeping() -> int:
    """Trim RQ registries and drop stale canceled job records."""
    from rq.exceptions import NoSuchJobError
    from rq.job import Job
    from rq.registry import CanceledJobRegistry, FailedJobRegistry, FinishedJobRegistry
    from rq.utils import as_text

    from .broker import get_queue
    from .serializer import EncryptedJSONSerializer

    removed = 0
    canceled_cutoff = time.time() - int(getattr(settings, "OCMO_TASKS_FAILURE_TTL", 86400))
    for queue_name in ("default", "sandbox"):
        queue = get_queue(queue_name)
        for registry_cls in (FinishedJobRegistry, FailedJobRegistry):
            registry = registry_cls(queue=queue)
            before = registry.get_job_count(cleanup=False)
            registry.cleanup()
            removed += before - registry.get_job_count(cleanup=False)

        # RQ never expires canceled entries (scored by cancel time).
        canceled = CanceledJobRegistry(queue=queue)
        for entry in queue.connection.zrangebyscore(canceled.key, 0, canceled_cutoff):
            job_id = as_text(cast(bytes, entry))
            try:
                Job.fetch(job_id, connection=queue.connection, serializer=EncryptedJSONSerializer).delete()
            except NoSuchJobError:
                pass
            queue.connection.zrem(canceled.key, job_id)
            removed += 1
    logger.info("Task housekeeping removed %s expired registry entries", removed)
    return removed


# on_commit=False: callers may wait on the result inside a transaction.
@ocmo_task(
    name="run_in_sandbox",
    task_type="Transformer",
    queue="sandbox",
    timeout=120,
    on_commit=False,
    present=_present_transformation,
)
def run_in_sandbox(
    body: str,
    config: dict,
    context: dict,
    *,
    timeout: float | None = None,
    memory_mb: int | None = None,
) -> dict:
    from .sandbox.runner import SandboxRunner

    runner = SandboxRunner()
    return runner.run_transformation(
        body,
        config,
        context,
        timeout=timeout,
        memory_mb=memory_mb,
    )
