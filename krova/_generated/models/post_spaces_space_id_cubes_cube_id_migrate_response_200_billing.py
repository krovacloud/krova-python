from enum import Enum


class PostSpacesSpaceIdCubesCubeIdMigrateResponse200Billing(str, Enum):
    MONTHLY = "monthly"

    def __str__(self) -> str:
        return str(self.value)
