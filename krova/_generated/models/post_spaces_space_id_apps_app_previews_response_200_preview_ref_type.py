from enum import Enum

from ..._open_enums import open_enum_member


class PostSpacesSpaceIdAppsAppPreviewsResponse200PreviewRefType(str, Enum):
    BRANCH = "branch"
    COMMIT = "commit"
    IMAGE = "image"
    PR = "pr"
    TAG = "tag"

    @classmethod
    def _missing_(cls, value: object) -> "PostSpacesSpaceIdAppsAppPreviewsResponse200PreviewRefType | None":
        return open_enum_member(cls, value)  # type: ignore[return-value]

    def __str__(self) -> str:
        return str(self.value)
