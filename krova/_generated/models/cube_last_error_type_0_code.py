from enum import Enum

from ..._open_enums import open_enum_member


class CubeLastErrorType0Code(str, Enum):
    CREATE_FAILED = "create_failed"
    DELETE_FAILED = "delete_failed"
    RECOVERING = "recovering"
    RECOVERY_FAILED = "recovery_failed"

    @classmethod
    def _missing_(cls, value: object) -> "CubeLastErrorType0Code | None":
        return open_enum_member(cls, value)  # type: ignore[return-value]

    def __str__(self) -> str:
        return str(self.value)
