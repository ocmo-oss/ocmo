from enum import StrEnum


class DiffChangeRequestAgainst(StrEnum):
    BASE = "base"
    LATEST = "latest"

    def __str__(self) -> str:
        return str(self.value)
