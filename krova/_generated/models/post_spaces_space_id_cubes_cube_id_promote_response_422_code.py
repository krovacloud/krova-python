from enum import Enum


class PostSpacesSpaceIdCubesCubeIdPromoteResponse422Code(str, Enum):
    IDEMPOTENCY_KEY_REUSED = "idempotency_key_reused"

    def __str__(self) -> str:
        return str(self.value)
