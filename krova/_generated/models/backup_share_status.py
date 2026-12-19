from enum import Enum

from ..._open_enums import open_enum_member


class BackupShareStatus(str, Enum):
    ACCEPTED = "accepted"
    CANCELED = "canceled"
    DECLINED = "declined"
    EXPIRED = "expired"
    PENDING = "pending"

    @classmethod
    def _missing_(cls, value: object) -> "BackupShareStatus | None":
        return open_enum_member(cls, value)  # type: ignore[return-value]

    def __str__(self) -> str:
        return str(self.value)
