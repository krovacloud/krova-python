from enum import Enum

from ..._open_enums import open_enum_member


class PostSpacesSpaceIdCubesCubeIdConvertResponse200Billing(str, Enum):
    POOL = "pool"

    @classmethod
    def _missing_(cls, value: object) -> "PostSpacesSpaceIdCubesCubeIdConvertResponse200Billing | None":
        return open_enum_member(cls, value)  # type: ignore[return-value]

    def __str__(self) -> str:
        return str(self.value)
