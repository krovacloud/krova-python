from enum import Enum

from ..._open_enums import open_enum_member


class DomainOriginScheme(str, Enum):
    HTTP = "http"
    HTTPS = "https"

    @classmethod
    def _missing_(cls, value: object) -> "DomainOriginScheme | None":
        return open_enum_member(cls, value)  # type: ignore[return-value]

    def __str__(self) -> str:
        return str(self.value)
