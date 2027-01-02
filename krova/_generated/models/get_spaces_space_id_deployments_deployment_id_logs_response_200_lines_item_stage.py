from enum import Enum

from ..._open_enums import open_enum_member


class GetSpacesSpaceIdDeploymentsDeploymentIdLogsResponse200LinesItemStage(str, Enum):
    BUILD = "build"
    DEPLOY = "deploy"

    @classmethod
    def _missing_(cls, value: object) -> "GetSpacesSpaceIdDeploymentsDeploymentIdLogsResponse200LinesItemStage | None":
        return open_enum_member(cls, value)  # type: ignore[return-value]

    def __str__(self) -> str:
        return str(self.value)
