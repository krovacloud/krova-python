from enum import Enum


class PutSpacesSpaceIdPoolResponse200Status(str, Enum):
    INCREASED = "increased"
    PURCHASED = "purchased"
    SCHEDULED = "scheduled"
    UNCHANGED = "unchanged"

    def __str__(self) -> str:
        return str(self.value)
