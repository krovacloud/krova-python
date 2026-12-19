from enum import Enum


class DeleteSpacesSpaceIdCubesCubeIdDemoteResponse422Code(str, Enum):
    IDEMPOTENCY_KEY_REUSED = "idempotency_key_reused"

    def __str__(self) -> str:
        return str(self.value)
