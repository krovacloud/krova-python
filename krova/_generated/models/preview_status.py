from enum import Enum


class PreviewStatus(str, Enum):
    CREATING = "creating"
    EXPIRED = "expired"
    FAILED = "failed"
    READY = "ready"
    REVOKED = "revoked"
    REVOKING = "revoking"

    def __str__(self) -> str:
        return str(self.value)
