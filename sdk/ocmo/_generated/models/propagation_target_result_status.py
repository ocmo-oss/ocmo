from enum import StrEnum


class PropagationTargetResultStatus(StrEnum):
    ERROR = "error"
    SKIPPED = "skipped"
    UNCHANGED = "unchanged"
    UPDATED = "updated"

    def __str__(self) -> str:
        return str(self.value)
