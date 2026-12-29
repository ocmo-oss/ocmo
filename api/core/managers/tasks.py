"""Task inspection and control (RQ backend)."""

from __future__ import annotations

import time
from dataclasses import dataclass
from datetime import UTC, datetime
from typing import TYPE_CHECKING, Any

from django.conf import settings
from rq.command import send_stop_job_command
from rq.exceptions import NoSuchJobError
from rq.job import Job
from rq.registry import (
    CanceledJobRegistry,
    DeferredJobRegistry,
    FailedJobRegistry,
    FinishedJobRegistry,
    ScheduledJobRegistry,
    StartedJobRegistry,
)
from rq.results import Result

from ..decorators import PermCheck, require_permissions
from ..exceptions import (
    TaskFailed,
    TaskInspectionUnavailable,
    TaskNotCancellable,
    TaskNotFound,
    TaskNotRetriable,
)
from ..tasks.allowlist import OcmoJob
from ..tasks.broker import get_queue, get_redis_connection, tasks_run_sync
from ..tasks.presentation import (
    meta_config_path,
    meta_namespace,
    meta_task_type,
    meta_transformators,
    present_task_parameters,
    present_task_result,
    sandbox_logical_status,
    task_display_name,
)
from ..tasks.registry import backend_supports_inspection
from ..tasks.serializer import EncryptedJSONSerializer

if TYPE_CHECKING:
    from .auth import AuthManager

STATUS_CHOICES = (
    "queued",
    "started",
    "scheduled",
    "deferred",
    "finished",
    "failed",
    "canceled",
)

SCAN_LIMIT_PER_REGISTRY = 500


def _task_list_access_action(self, namespace: str | None = None, **_) -> str | list[tuple[str, str]] | None:
    """Global admin for all tasks; otherwise ``namespace:write`` on the list filter namespace."""
    if self.auth.is_global_admin:
        return None
    if not namespace or namespace == "__none__":
        return "global:admin"
    return [("namespace:write", namespace)]


def _task_job_access_action(self, task_id: str, **_) -> str | list[tuple[str, str]] | None:
    """Global admin for jobs without namespace; otherwise ``namespace:write`` on the job namespace."""
    if self.auth.is_global_admin:
        return None
    ns = self._job_to_info(self._fetch(task_id)).namespace
    if not ns:
        return "global:admin"
    return [("namespace:write", ns)]


_task_list_access = PermCheck(action=_task_list_access_action)
_task_job_access = PermCheck(action=_task_job_access_action)


@dataclass(frozen=True)
class TaskInfo:
    id: str
    name: str
    queue: str
    status: str
    task_type: str
    namespace: str | None
    enqueued_at: datetime | None
    started_at: datetime | None
    ended_at: datetime | None
    error_summary: str | None
    origin: str | None
    config_path: str | None = None
    transformators: list[str] | None = None
    display_name: str | None = None


@dataclass(frozen=True, kw_only=True)
class TaskDetail(TaskInfo):
    """``kw_only`` keeps new optional ``TaskInfo`` fields from breaking subclass field order."""

    parameters: Any = None
    result: Any = None
    stacktrace: str | None = None


@dataclass(frozen=True)
class TaskStatusTotals:
    in_queue: int
    started: int
    succeeded: int
    failed: int


@dataclass(frozen=True)
class TaskStatsOverview:
    totals: TaskStatusTotals
    task_types: list[str]
    namespaces: list[str]


@dataclass(frozen=True)
class TaskListResult:
    items: list[TaskInfo]
    total: int
    page: int
    page_size: int


class TaskManager:
    def __init__(self, auth: AuthManager | None = None) -> None:
        self.auth = auth

    def _require_inspection(self) -> None:
        if not backend_supports_inspection():
            raise TaskInspectionUnavailable()

    def _fetch(self, task_id: str) -> Job:
        conn = get_redis_connection()
        try:
            return OcmoJob.fetch(task_id, connection=conn, serializer=EncryptedJSONSerializer)
        except NoSuchJobError as exc:
            raise TaskNotFound(task_id) from exc

    def _queues(self) -> list[Any]:
        return [get_queue("default"), get_queue("sandbox")]

    def _iter_jobs(self) -> list[Job]:
        """Newest jobs of every queue and state, up to SCAN_LIMIT_PER_REGISTRY each."""
        seen: set[str] = set()
        jobs: list[Job] = []
        for q in self._queues():
            # Queue lists append at the tail; registries are sorted sets, so read them in reverse.
            id_batches = [q.get_job_ids(max(q.count - SCAN_LIMIT_PER_REGISTRY, 0), SCAN_LIMIT_PER_REGISTRY)]
            registry_classes = (
                StartedJobRegistry,
                ScheduledJobRegistry,
                DeferredJobRegistry,
                FinishedJobRegistry,
                FailedJobRegistry,
                CanceledJobRegistry,
            )
            id_batches += [
                registry_cls(queue=q).get_job_ids(0, SCAN_LIMIT_PER_REGISTRY - 1, desc=True)
                for registry_cls in registry_classes
            ]
            for job_ids in id_batches:
                new_ids = [job_id for job_id in dict.fromkeys(job_ids) if job_id not in seen]
                seen.update(new_ids)
                fetched = OcmoJob.fetch_many(new_ids, connection=q.connection, serializer=EncryptedJSONSerializer)
                jobs.extend(job for job in fetched if job is not None)
        return jobs

    def _count_totals(self) -> TaskStatusTotals:
        """Totals from queue and registry sizes, so they are not capped by the scan window."""
        in_queue = started = succeeded = failed = 0
        canceled_cutoff = time.time() - int(getattr(settings, "OCMO_TASKS_FAILURE_TTL", 86400))
        for q in self._queues():
            in_queue += q.count
            in_queue += ScheduledJobRegistry(queue=q).get_job_count()
            in_queue += DeferredJobRegistry(queue=q).get_job_count()
            started += StartedJobRegistry(queue=q).get_job_count()
            succeeded += FinishedJobRegistry(queue=q).get_job_count()
            failed += FailedJobRegistry(queue=q).get_job_count()
            # RQ never expires canceled entries; skip the ones housekeeping has not trimmed yet.
            failed += q.connection.zcount(CanceledJobRegistry(queue=q).key, canceled_cutoff, "+inf")
        logical_failed = min(self._sandbox_logical_failure_count(), succeeded)
        succeeded -= logical_failed
        failed += logical_failed
        return TaskStatusTotals(in_queue=in_queue, started=started, succeeded=succeeded, failed=failed)

    def _sandbox_logical_failure_count(self) -> int:
        """Finished ``run_in_sandbox`` jobs that returned ``ok: false`` still sit in the finished registry."""
        q = get_queue("sandbox")
        job_ids = FinishedJobRegistry(queue=q).get_job_ids()
        count = 0
        for start in range(0, len(job_ids), SCAN_LIMIT_PER_REGISTRY):
            fetched = OcmoJob.fetch_many(
                job_ids[start : start + SCAN_LIMIT_PER_REGISTRY],
                connection=q.connection,
                serializer=EncryptedJSONSerializer,
            )
            for job in fetched:
                if job is None:
                    continue
                return_value = None
                try:
                    return_value = job.return_value()
                except ValueError, TypeError:
                    continue
                logical = sandbox_logical_status("finished", job.func_name, return_value)
                if logical is not None and logical[0] == "failed":
                    count += 1
        return count

    @require_permissions(_task_job_access)
    def get(self, task_id: str) -> TaskDetail:
        job = self._fetch(task_id)
        base = self._job_to_info(job)
        self._require_inspection()
        stack = None
        if job.is_failed and job.exc_info:
            stack = job.exc_info
        result_val = None
        if job.is_finished:
            try:
                result_val = job.return_value()
            except ValueError, TypeError:
                latest = job.latest_result(timeout=0)
                if latest is not None:
                    result_val = latest.return_value
        args = job.args or ()
        kwargs = job.kwargs or {}
        func_name = job.func_name
        parameters = (
            present_task_parameters(func_name, tuple(args), dict(kwargs), base.namespace)
            if func_name is not None
            else None
        )
        if isinstance(parameters, dict):
            if base.config_path:
                parameters.setdefault("config_path", base.config_path)
        return TaskDetail(
            **base.__dict__,
            parameters=parameters,
            result=present_task_result(result_val, func_name),
            stacktrace=stack,
        )

    def wait(self, task_id: str, timeout: float | None = 30.0) -> Any:
        job = self._fetch(task_id)
        deadline = time.monotonic() + (timeout or 30.0)
        while time.monotonic() < deadline:
            job.refresh()
            if job.is_failed:
                raise TaskFailed(task_id, job.exc_info or "Job failed")
            if job.is_finished:
                try:
                    return job.return_value()
                except ValueError:
                    result = job.latest_result(timeout=0)
                    if result is not None and result.type == Result.Type.FAILED:
                        raise TaskFailed(task_id, job.exc_info or "Job failed")
                    if result is not None:
                        return result.return_value
            time.sleep(0.02)
        raise TaskFailed(task_id, "Timed out waiting for task result")

    @require_permissions(_task_list_access)
    def list(
        self,
        *,
        status: str | None = None,
        task_type: str | None = None,
        namespace: str | None = None,
        task_id: str | None = None,
        display_name: str | None = None,
        enqueued_from: datetime | None = None,
        enqueued_to: datetime | None = None,
        page: int = 1,
        page_size: int = 50,
    ) -> TaskListResult:
        self._require_inspection()
        page_size = max(1, min(page_size, 100))
        page = max(1, page)

        infos = [self._job_to_info(job) for job in self._iter_jobs()]
        filtered = [
            t
            for t in infos
            if self._matches_filters(t, status, task_type, namespace, task_id, display_name, enqueued_from, enqueued_to)
        ]
        filtered.sort(key=lambda t: t.enqueued_at or datetime.min.replace(tzinfo=UTC), reverse=True)
        total = len(filtered)
        start = (page - 1) * page_size
        end = start + page_size
        return TaskListResult(items=filtered[start:end], total=total, page=page, page_size=page_size)

    @staticmethod
    def _matches_filters(
        task: TaskInfo,
        status: str | None,
        task_type: str | None,
        namespace: str | None,
        task_id: str | None,
        display_name: str | None,
        enqueued_from: datetime | None,
        enqueued_to: datetime | None,
    ) -> bool:
        if status and task.status != status:
            return False
        if task_type and task.task_type != task_type:
            return False
        if namespace:
            if namespace == "__none__":
                if task.namespace:
                    return False
            elif task.namespace != namespace:
                return False
        if task_id and task_id.lower() not in task.id.lower():
            return False
        if display_name:
            label = task.display_name or ""
            if display_name.lower() not in label.lower():
                return False
        if enqueued_from and (not task.enqueued_at or task.enqueued_at < enqueued_from):
            return False
        if enqueued_to and (not task.enqueued_at or task.enqueued_at > enqueued_to):
            return False
        return True

    @require_permissions(_task_list_access)
    def stats(self, *, namespace: str | None = None) -> TaskStatsOverview:
        self._require_inspection()
        types: set[str] = set()
        namespaces: set[str] = set()
        if namespace is None:
            for job in self._iter_jobs():
                info = self._job_to_info(job)
                types.add(info.task_type)
                if info.namespace:
                    namespaces.add(info.namespace)
            return TaskStatsOverview(
                totals=self._count_totals(),
                task_types=sorted(types),
                namespaces=sorted(namespaces),
            )

        in_queue = started = succeeded = failed = 0
        for job in self._iter_jobs():
            info = self._job_to_info(job)
            if not self._matches_filters(info, None, None, namespace, None, None, None, None):
                continue
            types.add(info.task_type)
            st = info.status
            if st in ("queued", "scheduled", "deferred"):
                in_queue += 1
            elif st == "started":
                started += 1
            elif st == "finished":
                succeeded += 1
            elif st in ("failed", "canceled"):
                failed += 1
        totals = TaskStatusTotals(in_queue=in_queue, started=started, succeeded=succeeded, failed=failed)
        return TaskStatsOverview(
            totals=totals,
            task_types=sorted(types),
            namespaces=[namespace] if namespace != "__none__" else [],
        )

    @require_permissions(_task_job_access)
    def cancel(self, task_id: str) -> None:
        job = self._fetch(task_id)
        status = job.get_status()
        if status in ("queued", "scheduled", "deferred"):
            job.cancel()
            job.cleanup(ttl=int(getattr(settings, "OCMO_TASKS_FAILURE_TTL", 86400)))
            return
        if status == "started":
            if tasks_run_sync():
                raise TaskNotCancellable(task_id, "Cannot cancel running jobs in synchronous test mode")
            if (job.func_name or "") == "run_in_sandbox":
                raise TaskNotCancellable(
                    task_id, "Cannot cancel a running transformator job; wait for the sandbox timeout"
                )
            send_stop_job_command(job.connection, task_id)
            job.cancel()
            return
        raise TaskNotCancellable(task_id, f"Job is already {status}")

    def _requeue_failed_job(self, task_id: str) -> None:
        job = self._fetch(task_id)
        status = job.get_status()
        if status != "failed":
            raise TaskNotRetriable(task_id, f"only failed tasks can be retried (status is {status})")
        job.requeue()

    @require_permissions(_task_job_access)
    def retry(self, task_id: str) -> TaskDetail:
        """Re-enqueue a failed task with the same arguments."""
        self._require_inspection()
        self._requeue_failed_job(task_id)
        return self.get(task_id)

    def requeue(self, task_id: str) -> TaskInfo:
        """Re-enqueue a failed task (CLI; no request auth context)."""
        self._require_inspection()
        self._requeue_failed_job(task_id)
        return self._job_to_info(self._fetch(task_id))

    def purge(self, *, status: str = "failed", queue: str = "default", limit: int = 100) -> int:
        self._require_inspection()
        q = get_queue(queue)
        mapping = {
            "failed": FailedJobRegistry,
            "finished": FinishedJobRegistry,
            "canceled": CanceledJobRegistry,
        }
        registry_cls = mapping.get(status)
        if registry_cls is None:
            return 0
        registry = registry_cls(queue=q)
        removed = 0
        for job_id in registry.get_job_ids(0, limit):
            try:
                OcmoJob.fetch(job_id, connection=q.connection, serializer=EncryptedJSONSerializer).delete()
                removed += 1
            except NoSuchJobError:
                continue
        return removed

    def _job_to_info(self, job: Job) -> TaskInfo:
        # Already loaded with the job; refreshing would cost a round trip per listed job.
        status: str = job.get_status(refresh=False)
        err = None
        if status == "failed":
            err = (job.exc_info or "")[:500] or "failed"
        origin = (job.meta or {}).get("origin")
        meta = job.meta or {}
        func_name = job.func_name or ""
        return_value = None
        if func_name == "run_in_sandbox" and status == "finished":
            try:
                return_value = job.return_value()
            except ValueError, TypeError:
                return_value = None
            logical = sandbox_logical_status(status, func_name, return_value)
            if logical is not None:
                status, logical_err = logical
                if logical_err:
                    err = logical_err
        return TaskInfo(
            id=job.id,
            name=func_name,
            queue=job.origin or "",
            status=status,
            task_type=meta_task_type(meta, func_name),
            namespace=meta_namespace(meta),
            enqueued_at=job.enqueued_at,
            started_at=job.started_at,
            ended_at=job.ended_at,
            error_summary=err,
            origin=origin,
            config_path=meta_config_path(meta),
            transformators=meta_transformators(meta),
            display_name=task_display_name(job),
        )
