from __future__ import annotations

from collections.abc import Mapping
from typing import Any, Self, TypeVar, cast

from attrs import define as _attrs_define

T = TypeVar(
    "T", bound="GetSpacesSpaceIdAppsPreviewsPreviewIdResponse200PreviewDeploymentType0"
)


@_attrs_define
class GetSpacesSpaceIdAppsPreviewsPreviewIdResponse200PreviewDeploymentType0:
    """
    Attributes:
        commit_sha (None | str):
        id (str):
        status (str):
    """

    commit_sha: None | str
    id: str
    status: str

    def to_dict(self) -> dict[str, Any]:
        commit_sha: None | str
        commit_sha = self.commit_sha

        id = self.id

        status = self.status

        field_dict: dict[str, Any] = {}

        field_dict.update(
            {
                "commitSha": commit_sha,
                "id": id,
                "status": status,
            }
        )

        return field_dict

    @classmethod
    def from_dict(cls, src_dict: Mapping[str, Any]) -> Self:
        d = dict(src_dict)

        def _parse_commit_sha(data: object) -> None | str:
            if data is None:
                return data
            return cast(None | str, data)

        commit_sha = _parse_commit_sha(d.pop("commitSha"))

        id = d.pop("id")

        status = d.pop("status")

        get_spaces_space_id_apps_previews_preview_id_response_200_preview_deployment_type_0 = cls(
            commit_sha=commit_sha,
            id=id,
            status=status,
        )

        return get_spaces_space_id_apps_previews_preview_id_response_200_preview_deployment_type_0
