from enum import StrEnum


class TransformatorSchemaType(StrEnum):
    GLOBAL = "global"
    SIMPLE = "simple"

    def __str__(self) -> str:
        return str(self.value)
