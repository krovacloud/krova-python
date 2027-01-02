from enum import Enum

from ..._open_enums import open_enum_member


class GetSpacesSpaceIdAppsAppDomainsDomainIdRecordsResponse200TlsState(str, Enum):
    ACTIVE = "active"
    EXPIRED = "expired"
    ISSUING = "issuing"
    PENDING = "pending"

    @classmethod
    def _missing_(cls, value: object) -> "GetSpacesSpaceIdAppsAppDomainsDomainIdRecordsResponse200TlsState | None":
        return open_enum_member(cls, value)  # type: ignore[return-value]

    def __str__(self) -> str:
        return str(self.value)
