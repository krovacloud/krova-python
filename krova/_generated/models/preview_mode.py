from enum import Enum

from ..._open_enums import open_enum_member


class PreviewMode(str, Enum):
    CONTROL = "control"
    VIEW = "view"

    @classmethod
    def _missing_(cls, value: object) -> "PreviewMode | None":
        return open_enum_member(cls, value)  # type: ignore[return-value]

    def __str__(self) -> str:
        return str(self.value)
