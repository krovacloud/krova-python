from enum import Enum

from ..._open_enums import open_enum_member


class DeleteSpacesSpaceIdCubesCubeIdResponse409ErrorCode(str, Enum):
    TERMINATION_PROTECTED = "termination_protected"

    @classmethod
    def _missing_(cls, value: object) -> "DeleteSpacesSpaceIdCubesCubeIdResponse409ErrorCode | None":
        return open_enum_member(cls, value)  # type: ignore[return-value]

    def __str__(self) -> str:
        return str(self.value)
