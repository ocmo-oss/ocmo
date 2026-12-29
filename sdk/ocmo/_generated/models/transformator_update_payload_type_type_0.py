from enum import StrEnum


class TransformatorUpdatePayloadTypeType0(StrEnum):
    GLOBAL = "global"
    SIMPLE = "simple"

    def __str__(self) -> str:
        return str(self.value)
