"""Background task inspection schemas."""

from __future__ import annotations

from datetime import datetime
from typing import Any, Literal

from ninja import Schema
from pydantic import Field

TaskStatusSchema = Literal[
    "queued",
    "started",
    "scheduled",
    "deferred",
    "finished",
    "failed",
    "canceled",
]


class TaskSchema(Schema):
    id: str = Field(..., description="Task id")
    task_type: str = Field(..., description="Category (Webhook, Transformer, System, …)")
    namespace: str | None = Field(default=None, description="Namespace context when known")
    status: TaskStatusSchema
    enqueued_at: datetime | None = None
    started_at: datetime | None = None
    ended_at: datetime | None = None
    error_summary: str | None = Field(
        default=None,
        description="Short failure message when status is failed",
    )
    origin: str | None = Field(default=None, description="Worker origin metadata when set")


class TaskDetailSchema(TaskSchema):
    parameters: Any = Field(default=None, description="Task inputs (secrets redacted)")
    result: Any = Field(default=None, description="Return value when finished")
    stacktrace: str | None = Field(default=None, description="Full traceback when failed")


class TaskListSchema(Schema):
    items: list[TaskSchema]
    total: int = Field(..., description="Total tasks matching filters (within scan window)")
    page: int
    page_size: int


class TaskStatusTotalsSchema(Schema):
    in_queue: int = Field(..., description="Queued, scheduled, or deferred")
    started: int
    succeeded: int = Field(..., description="Finished successfully")
    failed: int = Field(..., description="Failed or canceled")


class TaskStatsSchema(Schema):
    totals: TaskStatusTotalsSchema
    task_types: list[str]
    namespaces: list[str]
