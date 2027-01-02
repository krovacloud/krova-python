from enum import Enum


class PostSpacesSpaceIdAppsBodyKind(str, Enum):
    APP = "app"
    COMPOSE = "compose"
    DATABASE = "database"

    def __str__(self) -> str:
        return str(self.value)
