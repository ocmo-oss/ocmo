"""Human-facing labels and parameters for background tasks."""

from __future__ import annotations

from collections.abc import Mapping
from typing import Any

from .allowlist import get_spec


def meta_task_type(meta: Mapping[str, Any] | None, func_name: str) -> str:
    if meta and meta.get("ocmo_task_type"):
        return str(meta["ocmo_task_type"])
    spec = get_spec(func_name)
    return spec.task_type if spec else "Task"


def meta_namespace(meta: Mapping[str, Any] | None) -> str | None:
    if meta and meta.get("ocmo_namespace"):
        return str(meta["ocmo_namespace"])
    return None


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
        if namespace and isinstance(params, dict):
            params["namespace"] = namespace
        return params
    if args or kwargs:
        return {"args": list(args), "kwargs": kwargs}
    return None


def present_task_result(value: Any) -> Any:
    if value is None:
        return None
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
