from enum import Enum

from ..._open_enums import open_enum_member


class PreviewStatus(str, Enum):
    CREATING = "creating"
    EXPIRED = "expired"
    FAILED = "failed"
    READY = "ready"
    REVOKED = "revoked"
    REVOKING = "revoking"

    @classmethod
    def _missing_(cls, value: object) -> "PreviewStatus | None":
        return open_enum_member(cls, value)  # type: ignore[return-value]

    def __str__(self) -> str:
        return str(self.value)
