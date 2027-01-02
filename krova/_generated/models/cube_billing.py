from enum import Enum

from ..._open_enums import open_enum_member


class CubeBilling(str, Enum):
    APP = "app"
    LEGACY = "legacy"
    MONTHLY = "monthly"
    POOL = "pool"

    @classmethod
    def _missing_(cls, value: object) -> "CubeBilling | None":
        return open_enum_member(cls, value)  # type: ignore[return-value]

    def __str__(self) -> str:
        return str(self.value)
