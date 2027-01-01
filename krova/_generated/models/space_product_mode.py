from enum import Enum

from ..._open_enums import open_enum_member


class SpaceProductMode(str, Enum):
    APP_PLATFORM = "app_platform"
    LEGACY = "legacy"

    @classmethod
    def _missing_(cls, value: object) -> "SpaceProductMode | None":
        return open_enum_member(cls, value)  # type: ignore[return-value]

    def __str__(self) -> str:
        return str(self.value)
