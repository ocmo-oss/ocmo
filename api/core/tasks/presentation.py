"""Human-facing labels and parameters for background tasks."""

from __future__ import annotations

from collections.abc import Mapping
from typing import TYPE_CHECKING, Any

from .allowlist import get_spec

if TYPE_CHECKING:
    from rq.job import Job


def meta_task_type(meta: Mapping[str, Any] | None, func_name: str) -> str:
    if meta and meta.get("ocmo_task_type"):
        return str(meta["ocmo_task_type"])
    spec = get_spec(func_name)
    return spec.task_type if spec else "Task"


def meta_namespace(meta: Mapping[str, Any] | None) -> str | None:
    if meta and meta.get("ocmo_namespace"):
        return str(meta["ocmo_namespace"])
    return None


def meta_config_path(meta: Mapping[str, Any] | None) -> str | None:
    if meta and meta.get("ocmo_config_path"):
        return str(meta["ocmo_config_path"])
    return None


def meta_transformators(meta: Mapping[str, Any] | None) -> list[str] | None:
    if not meta:
        return None
    raw = meta.get("ocmo_transformators")
    if not raw:
        return None
    return [str(name) for name in raw]


def sandbox_logical_status(job_status: str, func_name: str | None, return_value: Any) -> tuple[str, str | None] | None:
    """``run_in_sandbox`` returns ``ok: false`` without raising; treat that as failed for inspection."""
    if func_name != "run_in_sandbox" or job_status != "finished":
        return None
    if not isinstance(return_value, dict):
        return None
    if return_value.get("ok"):
        return ("finished", None)
    err = str(return_value.get("error") or "Transformator failed")
    line = return_value.get("line")
    if line is not None:
        err = f"{err} (line {line})"
    return ("failed", err)


def task_display_name(job: Job) -> str | None:
    """Human-facing task name for the admin UI (webhook id, transformator name(s), or registered task name)."""
    func_name = job.func_name or ""
    meta = job.meta or {}
    args = job.args or ()

    if func_name == "deliver_webhook":
        return str(args[0]) if args else None

    if func_name == "run_in_sandbox":
        names = meta_transformators(meta)
        if names:
            return ", ".join(names)
        return None

    spec = get_spec(func_name)
    if spec is not None:
        return spec.name
    return func_name or None


def present_task_parameters(
    func_name: str,
    args: tuple[Any, ...],
    kwargs: dict[str, Any],
    namespace: str | None = None,
) -> Any:
    """Serialize task inputs for the admin UI using the task's own presenter."""
    spec = get_spec(func_name)
    if spec and spec.present:
        params = spec.present(args, kwargs)
        if isinstance(params, dict):
            if namespace:
                params["namespace"] = namespace
        return params
    if args or kwargs:
        return {"args": list(args), "kwargs": kwargs}
    return None


def present_task_result(value: Any, func_name: str | None = None) -> Any:
    if value is None:
        return None
    spec = get_spec(func_name) if func_name else None
    if spec and spec.present_result:
        return spec.present_result(value)
    if spec and spec.hide_result:
        return "(hidden)"
    if isinstance(value, (str, int, float, bool)):
        return value
    if isinstance(value, (bytes, bytearray, memoryview)):
        text = bytes(value).decode("utf-8", errors="replace")
        return text[:8000] + ("…" if len(text) > 8000 else "")
    if isinstance(value, Mapping):
        return dict(value)
    if isinstance(value, list):
        return value[:100]
    return repr(value)
