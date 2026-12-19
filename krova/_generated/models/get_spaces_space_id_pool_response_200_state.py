from enum import Enum

from ..._open_enums import open_enum_member


class GetSpacesSpaceIdPoolResponse200State(str, Enum):
    ACTIVE = "active"
    EXEMPT = "exempt"
    NO_PLAN = "no_plan"
    NO_POOL = "no_pool"

    @classmethod
    def _missing_(cls, value: object) -> "GetSpacesSpaceIdPoolResponse200State | None":
        return open_enum_member(cls, value)  # type: ignore[return-value]

    def __str__(self) -> str:
        return str(self.value)
