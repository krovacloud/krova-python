from enum import Enum


class PostSpacesSpaceIdPoolPreviewResponse200Kind(str, Enum):
    CANCEL = "cancel"
    CLEAR_PENDING = "clear_pending"
    DECREASE = "decrease"
    INCREASE = "increase"
    MIXED = "mixed"
    PURCHASE = "purchase"
    UNCHANGED = "unchanged"

    def __str__(self) -> str:
        return str(self.value)
