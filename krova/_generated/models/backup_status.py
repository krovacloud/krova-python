from enum import Enum

from ..._open_enums import open_enum_member


class BackupStatus(str, Enum):
    COMPLETE = "complete"
    CREATING = "creating"
    FAILED = "failed"
    PENDING = "pending"

    @classmethod
    def _missing_(cls, value: object) -> "BackupStatus | None":
        return open_enum_member(cls, value)  # type: ignore[return-value]

    def __str__(self) -> str:
        return str(self.value)
