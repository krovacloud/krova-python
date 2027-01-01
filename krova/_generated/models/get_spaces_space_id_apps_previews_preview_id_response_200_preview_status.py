from enum import Enum

from ..._open_enums import open_enum_member


class GetSpacesSpaceIdAppsPreviewsPreviewIdResponse200PreviewStatus(str, Enum):
    DELETED = "deleted"
    DEPLOYING = "deploying"
    FAILED = "failed"
    READY = "ready"
    STOPPED = "stopped"

    @classmethod
    def _missing_(cls, value: object) -> "GetSpacesSpaceIdAppsPreviewsPreviewIdResponse200PreviewStatus | None":
        return open_enum_member(cls, value)  # type: ignore[return-value]

    def __str__(self) -> str:
        return str(self.value)
