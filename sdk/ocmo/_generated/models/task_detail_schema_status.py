from enum import StrEnum


class TaskDetailSchemaStatus(StrEnum):
    CANCELED = "canceled"
    DEFERRED = "deferred"
    FAILED = "failed"
    FINISHED = "finished"
    QUEUED = "queued"
    SCHEDULED = "scheduled"
    STARTED = "started"

    def __str__(self) -> str:
        return str(self.value)
