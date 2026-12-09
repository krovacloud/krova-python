from enum import Enum


class CubeOperationType0(str, Enum):
    CREATING = "creating"
    DELETING = "deleting"
    MOVING = "moving"
    PAUSING = "pausing"
    RESIZING = "resizing"
    RESUMING = "resuming"
    STARTING = "starting"
    STOPPING = "stopping"

    def __str__(self) -> str:
        return str(self.value)
