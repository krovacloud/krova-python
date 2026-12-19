from enum import Enum

from ..._open_enums import open_enum_member


class DomainSecurityHeadersMode(str, Enum):
    APP_MANAGED = "app_managed"
    ENFORCED = "enforced"

    @classmethod
    def _missing_(cls, value: object) -> "DomainSecurityHeadersMode | None":
        return open_enum_member(cls, value)  # type: ignore[return-value]

    def __str__(self) -> str:
        return str(self.value)
