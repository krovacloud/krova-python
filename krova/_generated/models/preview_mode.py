from enum import Enum


class PreviewMode(str, Enum):
    CONTROL = "control"
    VIEW = "view"

    def __str__(self) -> str:
        return str(self.value)
