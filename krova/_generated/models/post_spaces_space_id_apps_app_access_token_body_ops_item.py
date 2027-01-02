from enum import Enum


class PostSpacesSpaceIdAppsAppAccessTokenBodyOpsItem(str, Enum):
    FILES_READ = "files.read"
    FILES_WRITE = "files.write"
    TERMINAL = "terminal"

    def __str__(self) -> str:
        return str(self.value)
