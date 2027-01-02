from enum import Enum

from ..._open_enums import open_enum_member


class GetSpacesSpaceIdAppsAppMetricsRange(str, Enum):
    VALUE_0 = "1h"
    VALUE_1 = "6h"
    VALUE_2 = "24h"
    VALUE_3 = "7d"

    @classmethod
    def _missing_(cls, value: object) -> "GetSpacesSpaceIdAppsAppMetricsRange | None":
        return open_enum_member(cls, value)  # type: ignore[return-value]

    def __str__(self) -> str:
        return str(self.value)
