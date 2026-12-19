from enum import Enum

from ..._open_enums import open_enum_member


class PostSpacesSpaceIdCubesCubeIdPromoteResponse200Billing(str, Enum):
    MONTHLY = "monthly"

    @classmethod
    def _missing_(cls, value: object) -> "PostSpacesSpaceIdCubesCubeIdPromoteResponse200Billing | None":
        return open_enum_member(cls, value)  # type: ignore[return-value]

    def __str__(self) -> str:
        return str(self.value)
