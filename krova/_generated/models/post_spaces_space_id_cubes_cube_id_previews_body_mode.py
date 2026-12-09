from enum import Enum


class PostSpacesSpaceIdCubesCubeIdPreviewsBodyMode(str, Enum):
    CONTROL = "control"
    VIEW = "view"

    def __str__(self) -> str:
        return str(self.value)
