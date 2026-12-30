from enum import Enum

from ..._open_enums import open_enum_member


class GetSpacesSpaceIdAppsAppDeploymentsResponse200ItemsItemStatus(str, Enum):
    BUILDING = "building"
    CANCELLED = "cancelled"
    DEPLOYING = "deploying"
    FAILED = "failed"
    QUEUED = "queued"
    SUCCEEDED = "succeeded"

    @classmethod
    def _missing_(cls, value: object) -> "GetSpacesSpaceIdAppsAppDeploymentsResponse200ItemsItemStatus | None":
        return open_enum_member(cls, value)  # type: ignore[return-value]

    def __str__(self) -> str:
        return str(self.value)
