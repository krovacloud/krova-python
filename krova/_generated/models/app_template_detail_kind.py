from enum import Enum

from ..._open_enums import open_enum_member


class AppTemplateDetailKind(str, Enum):
    COMPOSE_STACK = "compose-stack"
    SERVICES = "services"

    @classmethod
    def _missing_(cls, value: object) -> "AppTemplateDetailKind | None":
        return open_enum_member(cls, value)  # type: ignore[return-value]

    def __str__(self) -> str:
        return str(self.value)
