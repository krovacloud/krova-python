from enum import Enum

from ..._open_enums import open_enum_member


class GetSpacesSpaceIdAppsAppEnvExportResponse200KeysItemScope(str, Enum):
    BOTH = "both"
    BUILD = "build"
    RUNTIME = "runtime"

    @classmethod
    def _missing_(cls, value: object) -> "GetSpacesSpaceIdAppsAppEnvExportResponse200KeysItemScope | None":
        return open_enum_member(cls, value)  # type: ignore[return-value]

    def __str__(self) -> str:
        return str(self.value)
