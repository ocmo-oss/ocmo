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
    task_type: str = Field(..., description="Category (Webhook, Transformator, System, …)")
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
    config_path: str | None = Field(
        default=None,
        description="Config path for transformator sandbox jobs",
        examples=["apps/api/prod"],
    )
    transformators: list[str] | None = Field(
        default=None,
        description="Transformator names run in this sandbox job",
        examples=[["fix-encoding"]],
    )
    display_name: str | None = Field(
        default=None,
        description="Webhook entry id, transformator name(s), or registered system task name",
        examples=["notify-slack", "fix-encoding"],
    )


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


class TaskRetentionSchema(Schema):
    """How long job metadata stays in the broker (actual per-job TTLs may differ)."""

    default_result_ttl_seconds: int = Field(
        ...,
        description="Successful jobs use this TTL unless the task overrides it",
        examples=[3600],
    )
    default_failure_ttl_seconds: int = Field(
        ...,
        description="Failed jobs and canceled metadata retention",
        examples=[86400],
    )
    transformator_result_ttl_seconds: int = Field(
        7200,
        description="TTL for transformator sandbox jobs",
    )
    scan_limit_per_registry: int = Field(
        ...,
        description="Newest jobs per queue/state included in list filters and facets",
        examples=[500],
    )
    housekeeping_schedule: str = Field(
        ...,
        description="When expired registry entries are trimmed",
        examples=["Every 6 hours (UTC)"],
    )


class TaskStatsSchema(Schema):
    totals: TaskStatusTotalsSchema
    task_types: list[str]
    namespaces: list[str]
    retention: TaskRetentionSchema
