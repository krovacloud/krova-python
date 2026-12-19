from enum import Enum

from ..._open_enums import open_enum_member


class PutSpacesSpaceIdPoolResponse200Kind(str, Enum):
    CANCEL = "cancel"
    DECREASE = "decrease"

    @classmethod
    def _missing_(cls, value: object) -> "PutSpacesSpaceIdPoolResponse200Kind | None":
        return open_enum_member(cls, value)  # type: ignore[return-value]

    def __str__(self) -> str:
        return str(self.value)
