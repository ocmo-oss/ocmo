from enum import StrEnum


class ListChangeRequestsStatusType0(StrEnum):
    APPLIED = "applied"
    OPEN = "open"
    REJECTED = "rejected"
    WITHDRAWN = "withdrawn"

    def __str__(self) -> str:
        return str(self.value)
