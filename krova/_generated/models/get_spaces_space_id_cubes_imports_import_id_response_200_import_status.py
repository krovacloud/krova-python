from enum import Enum

from ..._open_enums import open_enum_member


class GetSpacesSpaceIdCubesImportsImportIdResponse200ImportStatus(str, Enum):
    COMPLETE = "complete"
    EXPIRED = "expired"
    FAILED = "failed"
    FINALIZING = "finalizing"
    PROVISIONING = "provisioning"
    UPLOADING = "uploading"

    @classmethod
    def _missing_(cls, value: object) -> "GetSpacesSpaceIdCubesImportsImportIdResponse200ImportStatus | None":
        return open_enum_member(cls, value)  # type: ignore[return-value]

    def __str__(self) -> str:
        return str(self.value)
