from enum import Enum

from ..._open_enums import open_enum_member


class PostSpacesSpaceIdCubesCubeIdResizeResponse403Code(str, Enum):
    FORBIDDEN_CUBE_SCOPED_KEY = "forbidden_cube_scoped_key"

    @classmethod
    def _missing_(cls, value: object) -> "PostSpacesSpaceIdCubesCubeIdResizeResponse403Code | None":
        return open_enum_member(cls, value)  # type: ignore[return-value]

    def __str__(self) -> str:
        return str(self.value)
