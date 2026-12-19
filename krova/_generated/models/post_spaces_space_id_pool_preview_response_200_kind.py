from enum import Enum

from ..._open_enums import open_enum_member


class PostSpacesSpaceIdPoolPreviewResponse200Kind(str, Enum):
    CANCEL = "cancel"
    CLEAR_PENDING = "clear_pending"
    DECREASE = "decrease"
    INCREASE = "increase"
    MIXED = "mixed"
    PURCHASE = "purchase"
    UNCHANGED = "unchanged"

    @classmethod
    def _missing_(cls, value: object) -> "PostSpacesSpaceIdPoolPreviewResponse200Kind | None":
        return open_enum_member(cls, value)  # type: ignore[return-value]

    def __str__(self) -> str:
        return str(self.value)
