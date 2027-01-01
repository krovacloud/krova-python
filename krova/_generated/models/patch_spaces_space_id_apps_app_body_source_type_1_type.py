from enum import Enum


class PatchSpacesSpaceIdAppsAppBodySourceType1Type(str, Enum):
    DROP = "drop"

    def __str__(self) -> str:
        return str(self.value)
