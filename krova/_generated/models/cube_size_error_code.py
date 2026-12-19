from enum import Enum


class CubeSizeErrorCode(str, Enum):
    INVALID_CUBE_SIZE = "invalid_cube_size"

    def __str__(self) -> str:
        return str(self.value)
