from enum import Enum

from ..._open_enums import open_enum_member


class PostSpacesSpaceIdCubesImportsImportIdCompleteResponse200Status(str, Enum):
    PROVISIONING = "provisioning"

    @classmethod
    def _missing_(cls, value: object) -> "PostSpacesSpaceIdCubesImportsImportIdCompleteResponse200Status | None":
        return open_enum_member(cls, value)  # type: ignore[return-value]

    def __str__(self) -> str:
        return str(self.value)
