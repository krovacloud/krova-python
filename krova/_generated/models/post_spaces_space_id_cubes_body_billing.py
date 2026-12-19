from enum import Enum


class PostSpacesSpaceIdCubesBodyBilling(str, Enum):
    MONTHLY = "monthly"
    POOL = "pool"

    def __str__(self) -> str:
        return str(self.value)
