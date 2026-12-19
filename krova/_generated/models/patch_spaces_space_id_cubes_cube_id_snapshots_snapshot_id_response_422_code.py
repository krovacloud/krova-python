from enum import Enum

from ..._open_enums import open_enum_member


class PatchSpacesSpaceIdCubesCubeIdSnapshotsSnapshotIdResponse422Code(str, Enum):
    SNAPSHOT_NOT_MANUAL = "snapshot_not_manual"

    @classmethod
    def _missing_(cls, value: object) -> "PatchSpacesSpaceIdCubesCubeIdSnapshotsSnapshotIdResponse422Code | None":
        return open_enum_member(cls, value)  # type: ignore[return-value]

    def __str__(self) -> str:
        return str(self.value)
