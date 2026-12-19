from enum import Enum

from ..._open_enums import open_enum_member


class DomainProxyProtocolType0(str, Enum):
    V1 = "v1"
    V2 = "v2"

    @classmethod
    def _missing_(cls, value: object) -> "DomainProxyProtocolType0 | None":
        return open_enum_member(cls, value)  # type: ignore[return-value]

    def __str__(self) -> str:
        return str(self.value)
