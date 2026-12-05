from enum import Enum


class GetSpacesSpaceIdWebhooksEndpointIdDeliveriesResponse403Code(str, Enum):
    FORBIDDEN_CUBE_SCOPED_KEY = "forbidden_cube_scoped_key"

    def __str__(self) -> str:
        return str(self.value)
