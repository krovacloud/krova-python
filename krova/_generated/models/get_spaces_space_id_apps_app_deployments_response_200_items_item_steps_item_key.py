from enum import Enum

from ..._open_enums import open_enum_member


class GetSpacesSpaceIdAppsAppDeploymentsResponse200ItemsItemStepsItemKey(str, Enum):
    BUILD = "build"
    LIVE = "live"
    PUBLISH = "publish"
    START = "start"
    VERIFY = "verify"

    @classmethod
    def _missing_(cls, value: object) -> "GetSpacesSpaceIdAppsAppDeploymentsResponse200ItemsItemStepsItemKey | None":
        return open_enum_member(cls, value)  # type: ignore[return-value]

    def __str__(self) -> str:
        return str(self.value)
