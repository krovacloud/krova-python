from enum import Enum

from ..._open_enums import open_enum_member


class BillingErrorCode(str, Enum):
    CAPACITY_FULL = "capacity_full"
    INSUFFICIENT_FUNDS = "insufficient_funds"
    NO_PLAN = "no_plan"
    NO_POOL = "no_pool"
    POOL_FULL = "pool_full"
    STOPPED_LIMIT = "stopped_limit"

    @classmethod
    def _missing_(cls, value: object) -> "BillingErrorCode | None":
        return open_enum_member(cls, value)  # type: ignore[return-value]

    def __str__(self) -> str:
        return str(self.value)
