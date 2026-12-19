from enum import Enum


class PutSpacesSpaceIdPoolResponse200Kind(str, Enum):
    CANCEL = "cancel"
    DECREASE = "decrease"

    def __str__(self) -> str:
        return str(self.value)
