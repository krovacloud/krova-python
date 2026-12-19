from enum import Enum

from ..._open_enums import open_enum_member


class PostSpacesSpaceIdCubesCubeIdResizeResponse400Dimension(str, Enum):
    CPU = "cpu"
    DISK = "disk"
    RAM = "ram"

    @classmethod
    def _missing_(cls, value: object) -> "PostSpacesSpaceIdCubesCubeIdResizeResponse400Dimension | None":
        return open_enum_member(cls, value)  # type: ignore[return-value]

    def __str__(self) -> str:
        return str(self.value)
