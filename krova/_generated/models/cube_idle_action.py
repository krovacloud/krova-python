from enum import Enum

from ..._open_enums import open_enum_member


class CubeIdleAction(str, Enum):
    DELETE = "delete"
    PAUSE = "pause"
    STOP = "stop"

    @classmethod
    def _missing_(cls, value: object) -> "CubeIdleAction | None":
        return open_enum_member(cls, value)  # type: ignore[return-value]

    def __str__(self) -> str:
        return str(self.value)
