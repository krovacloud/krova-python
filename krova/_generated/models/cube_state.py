from enum import Enum

from ..._open_enums import open_enum_member


class CubeState(str, Enum):
    BOOTING = "booting"
    DELETED = "deleted"
    ERROR = "error"
    PAUSED = "paused"
    PENDING = "pending"
    RESIZING = "resizing"
    RUNNING = "running"
    STOPPED = "stopped"
    STOPPING = "stopping"

    @classmethod
    def _missing_(cls, value: object) -> "CubeState | None":
        return open_enum_member(cls, value)  # type: ignore[return-value]

    def __str__(self) -> str:
        return str(self.value)
