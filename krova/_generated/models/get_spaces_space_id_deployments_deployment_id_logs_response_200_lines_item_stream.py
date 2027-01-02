from enum import Enum

from ..._open_enums import open_enum_member


class GetSpacesSpaceIdDeploymentsDeploymentIdLogsResponse200LinesItemStream(str, Enum):
    COMBINED = "combined"
    STDERR = "stderr"
    STDOUT = "stdout"
    SYSTEM = "system"

    @classmethod
    def _missing_(cls, value: object) -> "GetSpacesSpaceIdDeploymentsDeploymentIdLogsResponse200LinesItemStream | None":
        return open_enum_member(cls, value)  # type: ignore[return-value]

    def __str__(self) -> str:
        return str(self.value)
