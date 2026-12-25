"""Platform RQ task definitions (housekeeping, sandbox worker)."""

from __future__ import annotations

import logging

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
    on_commit=False,
)
def tasks_housekeeping() -> int:
    """Trim RQ registries and drop stale canceled job records."""
    from redis import Redis
    from rq.registry import CanceledJobRegistry, FailedJobRegistry, FinishedJobRegistry

    from .broker import get_queue, get_redis_connection

    removed = 0
    conn = get_redis_connection()
    for queue_name in ("default", "sandbox"):
        try:
            queue = get_queue(queue_name)
        except Exception:
            continue
        for registry_cls in (FinishedJobRegistry, FailedJobRegistry, CanceledJobRegistry):
            registry = registry_cls(queue=queue)
            cleaned = registry.cleanup()
            if cleaned:
                removed += cleaned
    if isinstance(conn, Redis):
        conn.delete("ocmo:tasks:housekeeping:last")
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
