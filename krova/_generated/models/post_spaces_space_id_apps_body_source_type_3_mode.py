from enum import Enum


class PostSpacesSpaceIdAppsBodySourceType3Mode(str, Enum):
    GIT = "git"
    PASTE = "paste"

    def __str__(self) -> str:
        return str(self.value)
