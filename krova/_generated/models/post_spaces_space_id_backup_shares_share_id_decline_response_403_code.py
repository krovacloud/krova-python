from enum import Enum

from ..._open_enums import open_enum_member


class PostSpacesSpaceIdBackupSharesShareIdDeclineResponse403Code(str, Enum):
    FORBIDDEN_CUBE_SCOPED_KEY = "forbidden_cube_scoped_key"

    @classmethod
    def _missing_(cls, value: object) -> "PostSpacesSpaceIdBackupSharesShareIdDeclineResponse403Code | None":
        return open_enum_member(cls, value)  # type: ignore[return-value]

    def __str__(self) -> str:
        return str(self.value)
