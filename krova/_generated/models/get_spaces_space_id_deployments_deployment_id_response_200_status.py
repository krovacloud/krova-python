from enum import Enum

from ..._open_enums import open_enum_member


class GetSpacesSpaceIdDeploymentsDeploymentIdResponse200Status(str, Enum):
    BUILDING = "building"
    CANCELLED = "cancelled"
    DEPLOYING = "deploying"
    FAILED = "failed"
    QUEUED = "queued"
    SUCCEEDED = "succeeded"

    @classmethod
    def _missing_(cls, value: object) -> "GetSpacesSpaceIdDeploymentsDeploymentIdResponse200Status | None":
        return open_enum_member(cls, value)  # type: ignore[return-value]

    def __str__(self) -> str:
        return str(self.value)
