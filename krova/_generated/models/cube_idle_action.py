from enum import Enum


class CubeIdleAction(str, Enum):
    DELETE = "delete"
    PAUSE = "pause"
    STOP = "stop"

    def __str__(self) -> str:
        return str(self.value)
