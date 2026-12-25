from enum import StrEnum


class ChangeRequestSchemaStatus(StrEnum):
    APPLIED = "applied"
    OPEN = "open"
    REJECTED = "rejected"
    WITHDRAWN = "withdrawn"

    def __str__(self) -> str:
        return str(self.value)
