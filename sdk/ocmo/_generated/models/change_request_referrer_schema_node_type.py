from enum import StrEnum


class ChangeRequestReferrerSchemaNodeType(StrEnum):
    CONFIG = "config"
    SECRET = "secret"
    TEMPLATE = "template"

    def __str__(self) -> str:
        return str(self.value)
