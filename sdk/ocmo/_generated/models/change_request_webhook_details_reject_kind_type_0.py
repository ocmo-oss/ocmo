from enum import StrEnum


class ChangeRequestWebhookDetailsRejectKindType0(StrEnum):
    SYSTEM = "system"
    USER = "user"
    WITHDRAWN = "withdrawn"

    def __str__(self) -> str:
        return str(self.value)
