"""@ocmo_task: calling a decorated task enqueues it; the worker runs the undecorated function."""

from __future__ import annotations

import functools
import inspect
import logging
import uuid
from collections.abc import Callable
from dataclasses import dataclass, replace
from datetime import UTC, datetime, timedelta
from typing import Any

from django.conf import settings
from django.db import transaction

from .allowlist import register_task
from .broker import get_queue, tasks_run_sync

logger = logging.getLogger(__name__)


@dataclass(frozen=True)
class TaskHandle:
    job_id: str
    queue_name: str

    def wait(self, timeout: float | None = 30.0) -> Any:
        from ..managers.tasks import TaskManager

        return TaskManager().wait(self.job_id, timeout=timeout)


@dataclass(frozen=True)
class TaskSpec:
    name: str
    func: Callable[..., Any]
    task_type: str
    queue: str
    timeout: int | None
    result_ttl: int
    failure_ttl: int
    retry: Any
    on_commit: bool
    namespace_from_owner: str | None
    present: Callable[[tuple, dict], Any] | None
    present_result: Callable[[Any], Any] | None = None
    hide_result: bool = False
    # Seconds a job may wait in the queue before the broker drops it.
    queue_ttl: int | None = None


@dataclass(frozen=True)
class BoundTask:
    """A task plus per-call context. Calling it enqueues a job."""

    spec: TaskSpec
    owner: Any = None
    run_after: datetime | timedelta | None = None
    job_id: str | None = None
    job_meta: dict[str, Any] | None = None

    def __call__(self, *args: Any, **kwargs: Any) -> TaskHandle:
        spec = self.spec
        meta = {"ocmo_task_type": spec.task_type}
        if self.owner is not None and spec.namespace_from_owner:
            meta["ocmo_namespace"] = getattr(self.owner, spec.namespace_from_owner).name
        if self.job_meta:
            meta.update(self.job_meta)
        job_id = self.job_id or uuid.uuid4().hex
        submit = functools.partial(_submit, spec, job_id, args, kwargs, meta, self.run_after)
        if spec.on_commit:
            transaction.on_commit(functools.partial(_submit_logged, submit, spec.name, job_id))
        else:
            submit()
        return TaskHandle(job_id=job_id, queue_name=spec.queue)

    def run(self, *args: Any, **kwargs: Any) -> Any:
        """Execute inline, bypassing the queue."""
        return self.spec.func(*args, **kwargs)

    def using(
        self,
        *,
        queue: str | None = None,
        run_after: datetime | timedelta | None = None,
        job_id: str | None = None,
        timeout: int | None = None,
        result_ttl: int | None = None,
        failure_ttl: int | None = None,
        queue_ttl: int | None = None,
        job_meta: dict[str, Any] | None = None,
    ) -> BoundTask:
        spec = self.spec
        if queue_ttl is not None:
            spec = replace(spec, queue_ttl=queue_ttl)
        if queue is not None:
            spec = replace(spec, queue=queue)
        if timeout is not None:
            spec = replace(spec, timeout=timeout)
        if result_ttl is not None:
            spec = replace(spec, result_ttl=result_ttl)
        if failure_ttl is not None:
            spec = replace(spec, failure_ttl=failure_ttl)
        return replace(
            self,
            spec=spec,
            run_after=run_after if run_after is not None else self.run_after,
            job_id=job_id if job_id is not None else self.job_id,
            job_meta=job_meta if job_meta is not None else self.job_meta,
        )


class TaskDescriptor(BoundTask):
    """What @ocmo_task returns. As a class attribute it binds the instance it is accessed on."""

    def __get__(self, instance: Any, owner: type | None = None) -> BoundTask:
        if instance is None:
            return self
        return BoundTask(spec=self.spec, owner=instance)


def _submit_logged(submit: Callable[[], None], name: str, job_id: str) -> None:
    """Enqueue after commit: the write already happened, so a broker failure must not fail the request."""
    try:
        submit()
    except Exception as exc:
        # No message or traceback: broker errors can echo job data (webhook bodies, signature headers).
        logger.error("Task %r (job %s) was not enqueued: %s", name, job_id, type(exc).__name__)


def _submit(
    spec: TaskSpec,
    job_id: str,
    args: tuple[Any, ...],
    kwargs: dict[str, Any],
    meta: dict[str, Any],
    run_after: datetime | timedelta | None,
) -> None:
    queue = get_queue(spec.queue)
    enqueue_kwargs: dict[str, Any] = {
        "args": args,
        "kwargs": kwargs,
        "job_id": job_id,
        # RQ stores this unencrypted; its default is the call string with the arguments.
        "description": spec.name,
        "job_timeout": spec.timeout
        if spec.timeout is not None
        else int(getattr(settings, "OCMO_TASKS_DEFAULT_TIMEOUT", 300)),
        "result_ttl": spec.result_ttl,
        "failure_ttl": spec.failure_ttl,
        "meta": meta,
    }
    if job_id.startswith("cron-"):
        enqueue_kwargs["unique"] = True
    if spec.retry is not None:
        enqueue_kwargs["retry"] = spec.retry
    if spec.queue_ttl is not None:
        enqueue_kwargs["ttl"] = spec.queue_ttl

    if run_after is None:
        queue.enqueue(spec.name, **enqueue_kwargs)
        return
    if isinstance(run_after, timedelta):
        run_after = datetime.now(UTC) + run_after
    queue.enqueue_at(run_after, spec.name, **enqueue_kwargs)


def ocmo_task(
    *,
    name: str,
    task_type: str | None = None,
    queue: str = "default",
    timeout: int | None = None,
    result_ttl: int | None = None,
    failure_ttl: int | None = None,
    retry: Any = None,
    on_commit: bool = True,
    namespace_from_owner: str | None = None,
    present: Callable[[tuple, dict], Any] | None = None,
    present_result: Callable[[Any], Any] | None = None,
    hide_result: bool = False,
) -> Callable[[Callable[..., Any]], TaskDescriptor]:
    """Register a stateless function as an OCMO task.

    ``name`` is stored in queued jobs, so treat it as a stable contract. Decorated
    functions never receive ``self``; use ``namespace_from_owner`` to record the
    namespace of the object the task was called on (job metadata only).
    """

    def decorator(fn: Callable[..., Any]) -> TaskDescriptor:
        if next(iter(inspect.signature(fn).parameters), None) == "self":
            raise TypeError(f"Task {name!r} must be stateless: {fn.__qualname__} takes 'self'")
        spec = TaskSpec(
            name=name,
            func=fn,
            task_type=task_type or name.replace("_", " ").title(),
            queue=queue,
            timeout=timeout,
            result_ttl=result_ttl if result_ttl is not None else int(getattr(settings, "OCMO_TASKS_RESULT_TTL", 3600)),
            failure_ttl=failure_ttl
            if failure_ttl is not None
            else int(getattr(settings, "OCMO_TASKS_FAILURE_TTL", 86400)),
            retry=retry,
            on_commit=on_commit,
            namespace_from_owner=namespace_from_owner,
            present=present,
            present_result=present_result,
            hide_result=hide_result,
        )
        register_task(spec)
        return TaskDescriptor(spec=spec)

    return decorator


def backend_supports_inspection() -> bool:
    return not tasks_run_sync()
