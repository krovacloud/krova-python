from enum import Enum


class CubeIdleAction(str, Enum):
    DELETE = "delete"
    STOP = "stop"

    def __str__(self) -> str:
        return str(self.value)
