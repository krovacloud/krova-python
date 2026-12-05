from enum import Enum


class PostSpacesSpaceIdCubesCubeIdPowerOffResponse409Code(str, Enum):
    POWER_OFF_IN_PROGRESS = "power_off_in_progress"

    def __str__(self) -> str:
        return str(self.value)
