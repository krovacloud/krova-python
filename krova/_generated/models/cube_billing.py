from enum import Enum


class CubeBilling(str, Enum):
    LEGACY = "legacy"
    MONTHLY = "monthly"
    POOL = "pool"

    def __str__(self) -> str:
        return str(self.value)
