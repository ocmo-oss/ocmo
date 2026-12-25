from enum import StrEnum


class ChangeRequestSchemaNodeType(StrEnum):
    CONFIG = "config"
    SECRET = "secret"
    TEMPLATE = "template"

    def __str__(self) -> str:
        return str(self.value)
