from enum import Enum

from ..._open_enums import open_enum_member


class CubeSizeErrorCode(str, Enum):
    INVALID_CUBE_SIZE = "invalid_cube_size"

    @classmethod
    def _missing_(cls, value: object) -> "CubeSizeErrorCode | None":
        return open_enum_member(cls, value)  # type: ignore[return-value]

    def __str__(self) -> str:
        return str(self.value)
