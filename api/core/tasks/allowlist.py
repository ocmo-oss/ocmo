"""Name-keyed task registry and the RQ job class that only runs registered tasks."""

from __future__ import annotations

from collections.abc import Callable
from typing import TYPE_CHECKING, Any

from rq.job import Job

if TYPE_CHECKING:
    from .registry import TaskSpec

_TASKS: dict[str, TaskSpec] = {}


def register_task(spec: TaskSpec) -> None:
    if spec.name in _TASKS:
        raise ValueError(f"Task {spec.name!r} is already registered")
    _TASKS[spec.name] = spec


def get_spec(func_name: str) -> TaskSpec | None:
    return _TASKS.get(func_name)


def resolve_task(func_name: str) -> Callable[..., Any]:
    spec = get_spec(func_name)
    if spec is None:
        raise RuntimeError(f"Refusing to run unregistered task {func_name!r}")
    return spec.func


class OcmoJob(Job):
    @property
    def func(self) -> Callable[..., Any]:
        func_name = self.func_name
        if func_name is None:
            raise RuntimeError(f"Job {self.id!r} has no func_name")
        return resolve_task(func_name)
