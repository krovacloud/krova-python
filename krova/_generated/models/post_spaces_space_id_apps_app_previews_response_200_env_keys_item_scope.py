from enum import Enum

from ..._open_enums import open_enum_member


class PostSpacesSpaceIdAppsAppPreviewsResponse200EnvKeysItemScope(str, Enum):
    BOTH = "both"
    BUILD = "build"
    RUNTIME = "runtime"

    @classmethod
    def _missing_(cls, value: object) -> "PostSpacesSpaceIdAppsAppPreviewsResponse200EnvKeysItemScope | None":
        return open_enum_member(cls, value)  # type: ignore[return-value]

    def __str__(self) -> str:
        return str(self.value)
