from enum import Enum


class GetSpacesSpaceIdPoolResponse200State(str, Enum):
    ACTIVE = "active"
    EXEMPT = "exempt"
    NO_PLAN = "no_plan"
    NO_POOL = "no_pool"

    def __str__(self) -> str:
        return str(self.value)
