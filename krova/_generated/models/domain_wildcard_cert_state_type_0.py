from enum import Enum

from ..._open_enums import open_enum_member


class DomainWildcardCertStateType0(str, Enum):
    FAILED = "failed"
    ISSUING = "issuing"
    PENDING_DELEGATION = "pending_delegation"
    READY = "ready"

    @classmethod
    def _missing_(cls, value: object) -> "DomainWildcardCertStateType0 | None":
        return open_enum_member(cls, value)  # type: ignore[return-value]

    def __str__(self) -> str:
        return str(self.value)
