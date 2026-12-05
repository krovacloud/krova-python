from enum import Enum


class PatchSpacesSpaceIdCubesCubeIdSnapshotsSnapshotIdResponse422Code(str, Enum):
    SNAPSHOT_NOT_MANUAL = "snapshot_not_manual"

    def __str__(self) -> str:
        return str(self.value)
