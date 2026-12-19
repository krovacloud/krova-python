from enum import Enum

from ..._open_enums import open_enum_member


class DnsRecordId(str, Enum):
    CERTIFICATE = "certificate"
    OWNERSHIP = "ownership"
    ROUTING = "routing"

    @classmethod
    def _missing_(cls, value: object) -> "DnsRecordId | None":
        return open_enum_member(cls, value)  # type: ignore[return-value]

    def __str__(self) -> str:
        return str(self.value)
