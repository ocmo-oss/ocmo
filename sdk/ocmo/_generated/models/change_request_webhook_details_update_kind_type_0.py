from enum import StrEnum


class ChangeRequestWebhookDetailsUpdateKindType0(StrEnum):
    CONTENT = "content"
    METADATA = "metadata"

    def __str__(self) -> str:
        return str(self.value)
