from enum import Enum


class CubeLastErrorType0Code(str, Enum):
    CREATE_FAILED = "create_failed"
    DELETE_FAILED = "delete_failed"
    RECOVERING = "recovering"
    RECOVERY_FAILED = "recovery_failed"

    def __str__(self) -> str:
        return str(self.value)
