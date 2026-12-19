from enum import Enum


class BillingErrorCode(str, Enum):
    CAPACITY_FULL = "capacity_full"
    INSUFFICIENT_FUNDS = "insufficient_funds"
    NO_PLAN = "no_plan"
    NO_POOL = "no_pool"
    POOL_FULL = "pool_full"
    STOPPED_LIMIT = "stopped_limit"

    def __str__(self) -> str:
        return str(self.value)
