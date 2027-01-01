from enum import Enum

from ..._open_enums import open_enum_member


class GetSpacesSpaceIdAppsAppEnvExportFormat(str, Enum):
    DOTENV = "dotenv"
    JSON = "json"

    @classmethod
    def _missing_(cls, value: object) -> "GetSpacesSpaceIdAppsAppEnvExportFormat | None":
        return open_enum_member(cls, value)  # type: ignore[return-value]

    def __str__(self) -> str:
        return str(self.value)
