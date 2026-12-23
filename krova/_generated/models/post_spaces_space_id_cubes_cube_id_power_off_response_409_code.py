from enum import Enum

from ..._open_enums import open_enum_member


class PostSpacesSpaceIdCubesCubeIdPowerOffResponse409Code(str, Enum):
    POWER_OFF_IN_PROGRESS = "power_off_in_progress"
    SNAPSHOT_IN_PROGRESS = "snapshot_in_progress"

    @classmethod
    def _missing_(cls, value: object) -> "PostSpacesSpaceIdCubesCubeIdPowerOffResponse409Code | None":
        return open_enum_member(cls, value)  # type: ignore[return-value]

    def __str__(self) -> str:
        return str(self.value)
