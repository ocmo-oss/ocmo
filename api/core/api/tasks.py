"""Global background task inspection."""

from __future__ import annotations

from datetime import datetime

from ninja import Query, Router

from ..managers.auth import AuthManager
from ..managers.tasks import STATUS_CHOICES, TaskManager
from ..operation_ids import CANCEL_TASK, GET_TASK, LIST_TASK_STATS, LIST_TASKS, RETRY_TASK
from ..schemas import ErrorSchema, InfoSchema
from ..schemas.tasks import TaskDetailSchema, TaskListSchema, TaskSchema, TaskStatsSchema, TaskStatusTotalsSchema

router = Router()


@router.get(
    "/tasks/",
    response={200: TaskListSchema, 403: ErrorSchema, 503: ErrorSchema},
    tags=["Tasks"],
    operation_id=LIST_TASKS,
)
def list_tasks(
    request,
    status: str | None = None,
    task_type: str | None = None,
    namespace: str | None = None,
    task_id: str | None = Query(None, alias="id"),
    enqueued_from: datetime | None = None,
    enqueued_to: datetime | None = None,
    page: int = Query(1, ge=1),
    page_size: int = Query(50, ge=1, le=100),
):
    """List background tasks (global administrator only).

    Filtering and ``total`` cover the newest 500 jobs per queue and state.
    """
    if status is not None and status not in STATUS_CHOICES:
        raise ValueError(f"status must be one of: {', '.join(STATUS_CHOICES)}")
    auth = AuthManager.from_request(request)
    result = TaskManager(auth=auth).list(
        status=status,
        task_type=task_type,
        namespace=namespace,
        task_id=task_id,
        enqueued_from=enqueued_from,
        enqueued_to=enqueued_to,
        page=page,
        page_size=page_size,
    )
    return TaskListSchema(
        items=[TaskSchema.model_validate(item, from_attributes=True) for item in result.items],
        total=result.total,
        page=result.page,
        page_size=result.page_size,
    )


@router.get(
    "/tasks/~stats/",
    response={200: TaskStatsSchema, 403: ErrorSchema, 503: ErrorSchema},
    tags=["Tasks"],
    operation_id=LIST_TASK_STATS,
)
def task_stats(request):
    """Task status totals and filter facets (global administrator only).

    Totals count all retained jobs; ``task_types`` and ``namespaces`` come from the newest 500 per queue and state.
    """
    auth = AuthManager.from_request(request)
    overview = TaskManager(auth=auth).stats()
    return TaskStatsSchema(
        totals=TaskStatusTotalsSchema(
            in_queue=overview.totals.in_queue,
            started=overview.totals.started,
            succeeded=overview.totals.succeeded,
            failed=overview.totals.failed,
        ),
        task_types=overview.task_types,
        namespaces=overview.namespaces,
    )


@router.get(
    "/tasks/{task_id}",
    response={200: TaskDetailSchema, 403: ErrorSchema, 404: ErrorSchema, 503: ErrorSchema},
    tags=["Tasks"],
    operation_id=GET_TASK,
)
def get_task(request, task_id: str):
    """Get one background task (global administrator only)."""
    auth = AuthManager.from_request(request)
    detail = TaskManager(auth=auth).get(task_id)
    return TaskDetailSchema.model_validate(detail, from_attributes=True)


@router.post(
    "/tasks/{task_id}/~cancel/",
    response={204: InfoSchema, 403: ErrorSchema, 404: ErrorSchema, 409: ErrorSchema, 503: ErrorSchema},
    tags=["Tasks"],
    operation_id=CANCEL_TASK,
)
def cancel_task(request, task_id: str):
    """Cancel a queued or running background task (global administrator only)."""
    auth = AuthManager.from_request(request)
    TaskManager(auth=auth).cancel(task_id)
    return 204, {"details": f"Task {task_id} canceled"}


@router.post(
    "/tasks/{task_id}/~retry/",
    response={200: TaskDetailSchema, 403: ErrorSchema, 404: ErrorSchema, 409: ErrorSchema, 503: ErrorSchema},
    tags=["Tasks"],
    operation_id=RETRY_TASK,
)
def retry_task(request, task_id: str):
    """Re-enqueue a failed background task (global administrator only)."""
    auth = AuthManager.from_request(request)
    detail = TaskManager(auth=auth).retry(task_id)
    return TaskDetailSchema.model_validate(detail, from_attributes=True)
