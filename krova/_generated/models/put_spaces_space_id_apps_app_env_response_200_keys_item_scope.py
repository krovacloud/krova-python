from enum import Enum

from ..._open_enums import open_enum_member


class PutSpacesSpaceIdAppsAppEnvResponse200KeysItemScope(str, Enum):
    BOTH = "both"
    BUILD = "build"
    RUNTIME = "runtime"

    @classmethod
    def _missing_(cls, value: object) -> "PutSpacesSpaceIdAppsAppEnvResponse200KeysItemScope | None":
        return open_enum_member(cls, value)  # type: ignore[return-value]

    def __str__(self) -> str:
        return str(self.value)
