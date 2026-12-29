"""Platform RQ task definitions (housekeeping, sandbox worker)."""

from __future__ import annotations

import logging
import time
from collections.abc import Mapping
from typing import Any, cast

from django.conf import settings

from .registry import ocmo_task

logger = logging.getLogger(__name__)


def _present_transformation(args: tuple, kwargs: dict) -> dict:
    """Admin UI view of a sandbox job. Scripts and config data are never shown: they can hold secrets."""
    functions, items = (*args, [], [])[:2]
    return {
        "transformators": [name for name, _body in functions],
        "items": len(items),
    }


_TRANSFORMATION_NO_DATA = "No data returned due to exception."


def _config_object_field_phrase(count: int) -> str:
    return f"{count} field{'s' if count != 1 else ''}"


def _human_summarize_config_data(value: Any) -> str:
    """Describe transformator output (config payloads only), never field values."""
    if value is None:
        return "No configuration data was returned."
    if isinstance(value, Mapping):
        n = len(value)
        return f"A configuration object with {_config_object_field_phrase(n)} was returned."
    if isinstance(value, list):
        n = len(value)
        if n == 0:
            return "No configuration data was returned."
        if n == 1:
            return _human_summarize_config_data(value[0])
        shapes = {
            _config_object_field_phrase(len(item)) if isinstance(item, Mapping) else type(item).__name__
            for item in value[:20]
        }
        if len(shapes) == 1:
            only = next(iter(shapes))
            if only.endswith("fields") or only.endswith("field"):
                return f"{n} configuration objects were returned (each with {only})."
        return f"{n} configuration objects were returned."
    if isinstance(value, str):
        n = len(value)
        return f"A text value ({n} character{'s' if n != 1 else ''}) was returned."
    if isinstance(value, (bytes, bytearray, memoryview)):
        n = len(value)
        return f"A binary value ({n} byte{'s' if n != 1 else ''}) was returned."
    if isinstance(value, bool):
        return "A boolean value was returned."
    if isinstance(value, int):
        return "An integer value was returned."
    if isinstance(value, float):
        return "A number was returned."
    return f"A {type(value).__name__} value was returned."


def _present_transformation_result(value: Any) -> str:
    """Admin UI summary of transformator output without config contents or envelope fields."""
    if not isinstance(value, Mapping):
        return _human_summarize_config_data(value)

    if value.get("ok") is False:
        return _TRANSFORMATION_NO_DATA

    if value.get("ok") is not True:
        return _TRANSFORMATION_NO_DATA

    if "items" not in value:
        return _TRANSFORMATION_NO_DATA

    return _human_summarize_config_data(value["items"])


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
# Short TTLs: arguments and result carry resolved config data.
@ocmo_task(
    name="run_in_sandbox",
    task_type="Transformator",
    queue="sandbox",
    timeout=120,
    result_ttl=7200,
    failure_ttl=7200,
    on_commit=False,
    present=_present_transformation,
    present_result=_present_transformation_result,
)
def run_in_sandbox(functions: list, items: list, context: dict, capture_output: bool = False) -> dict:
    """Run transformator functions over config data; author mistakes come back as ``ok: False``."""
    from ..exceptions import SandboxError, SandboxUnavailable
    from .sandbox.runner import SandboxRunner

    try:
        return SandboxRunner().run_functions(
            [(name, body) for name, body in functions], items, context, capture_output=capture_output
        )
    except SandboxUnavailable:
        raise
    except SandboxError as exc:
        response = {"ok": False, "function": None, "error": str(exc), "line": None}
        if capture_output:
            response["output"] = getattr(exc, "output", "")
            response["output_truncated"] = getattr(exc, "output_truncated", False)
        return response
