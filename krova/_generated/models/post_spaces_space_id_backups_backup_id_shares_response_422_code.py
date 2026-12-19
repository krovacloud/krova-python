from enum import Enum

from ..._open_enums import open_enum_member


class PostSpacesSpaceIdBackupsBackupIdSharesResponse422Code(str, Enum):
    IDEMPOTENCY_KEY_REUSED = "idempotency_key_reused"

    @classmethod
    def _missing_(cls, value: object) -> "PostSpacesSpaceIdBackupsBackupIdSharesResponse422Code | None":
        return open_enum_member(cls, value)  # type: ignore[return-value]

    def __str__(self) -> str:
        return str(self.value)
