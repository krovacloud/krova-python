from enum import Enum


class PostSpacesSpaceIdAppsAppAccessTokenBodyShell(str, Enum):
    ASH = "ash"
    BASH = "bash"
    SH = "sh"
    ZSH = "zsh"

    def __str__(self) -> str:
        return str(self.value)
