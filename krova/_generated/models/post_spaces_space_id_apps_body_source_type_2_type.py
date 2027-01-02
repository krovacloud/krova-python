from enum import Enum


class PostSpacesSpaceIdAppsBodySourceType2Type(str, Enum):
    IMAGE = "image"

    def __str__(self) -> str:
        return str(self.value)
