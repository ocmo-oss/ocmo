from enum import StrEnum


class TransformatorPayloadType(StrEnum):
    GLOBAL = "global"
    SIMPLE = "simple"

    def __str__(self) -> str:
        return str(self.value)
