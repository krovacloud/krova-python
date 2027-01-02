from enum import Enum


class PutSpacesSpaceIdEnvBodyScope(str, Enum):
    BOTH = "both"
    BUILD = "build"
    RUNTIME = "runtime"

    def __str__(self) -> str:
        return str(self.value)
