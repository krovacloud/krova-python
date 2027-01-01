from enum import Enum

from ..._open_enums import open_enum_member


class GetSpacesSpaceIdAppsAppPreviewsResponse200ItemsItemStatus(str, Enum):
    DELETED = "deleted"
    DEPLOYING = "deploying"
    FAILED = "failed"
    READY = "ready"
    STOPPED = "stopped"

    @classmethod
    def _missing_(cls, value: object) -> "GetSpacesSpaceIdAppsAppPreviewsResponse200ItemsItemStatus | None":
        return open_enum_member(cls, value)  # type: ignore[return-value]

    def __str__(self) -> str:
        return str(self.value)
