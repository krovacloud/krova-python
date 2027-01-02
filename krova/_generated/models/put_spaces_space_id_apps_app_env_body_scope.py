from enum import Enum


class PutSpacesSpaceIdAppsAppEnvBodyScope(str, Enum):
    BOTH = "both"
    BUILD = "build"
    RUNTIME = "runtime"

    def __str__(self) -> str:
        return str(self.value)
