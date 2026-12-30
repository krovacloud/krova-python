from enum import Enum

from ..._open_enums import open_enum_member


class GetSpacesSpaceIdDeploymentsDeploymentIdResponse200StepsItemState(str, Enum):
    CURRENT = "current"
    DONE = "done"
    FAILED = "failed"
    PENDING = "pending"
    SKIPPED = "skipped"

    @classmethod
    def _missing_(cls, value: object) -> "GetSpacesSpaceIdDeploymentsDeploymentIdResponse200StepsItemState | None":
        return open_enum_member(cls, value)  # type: ignore[return-value]

    def __str__(self) -> str:
        return str(self.value)
