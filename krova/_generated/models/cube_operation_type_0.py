from enum import Enum

from ..._open_enums import open_enum_member


class CubeOperationType0(str, Enum):
    CREATING = "creating"
    DELETING = "deleting"
    MOVING = "moving"
    PAUSING = "pausing"
    RESIZING = "resizing"
    RESUMING = "resuming"
    STARTING = "starting"
    STOPPING = "stopping"

    @classmethod
    def _missing_(cls, value: object) -> "CubeOperationType0 | None":
        return open_enum_member(cls, value)  # type: ignore[return-value]

    def __str__(self) -> str:
        return str(self.value)
