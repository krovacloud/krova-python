from __future__ import annotations

import datetime
from collections.abc import Mapping
from typing import TYPE_CHECKING, Any, Self, TypeVar, cast

from attrs import define as _attrs_define
from dateutil.parser import isoparse

from ..models.get_spaces_space_id_apps_previews_preview_id_response_200_preview_ref_type import (
    GetSpacesSpaceIdAppsPreviewsPreviewIdResponse200PreviewRefType,
)
from ..models.get_spaces_space_id_apps_previews_preview_id_response_200_preview_status import (
    GetSpacesSpaceIdAppsPreviewsPreviewIdResponse200PreviewStatus,
)

if TYPE_CHECKING:
    from ..models.get_spaces_space_id_apps_previews_preview_id_response_200_preview_deployment_type_0 import (
        GetSpacesSpaceIdAppsPreviewsPreviewIdResponse200PreviewDeploymentType0,
    )
    from ..models.get_spaces_space_id_apps_previews_preview_id_response_200_preview_link_type_0 import (
        GetSpacesSpaceIdAppsPreviewsPreviewIdResponse200PreviewLinkType0,
    )


T = TypeVar("T", bound="GetSpacesSpaceIdAppsPreviewsPreviewIdResponse200Preview")


@_attrs_define
class GetSpacesSpaceIdAppsPreviewsPreviewIdResponse200Preview:
    """A preview app of a base app with its source identity, link metadata and PR fields. Env values are never included.

    Attributes:
        base_app_id (None | str):
        commit_sha (None | str): Checked-out commit SHA for a commit or pull request preview.
        created_at (datetime.datetime):
        deployment (GetSpacesSpaceIdAppsPreviewsPreviewIdResponse200PreviewDeploymentType0 | None):
        expires_at (datetime.datetime | None):
        hostname (None | str):
        id (str):
        link (GetSpacesSpaceIdAppsPreviewsPreviewIdResponse200PreviewLinkType0 | None):
        pull_request_number (int | None): GitHub pull request number for a `pr` preview.
        pull_request_url (None | str):
        ready_at (datetime.datetime | None):
        ref (str):
        ref_type (GetSpacesSpaceIdAppsPreviewsPreviewIdResponse200PreviewRefType):
        status (GetSpacesSpaceIdAppsPreviewsPreviewIdResponse200PreviewStatus):
        title (None | str):
    """

    base_app_id: None | str
    commit_sha: None | str
    created_at: datetime.datetime
    deployment: (
        GetSpacesSpaceIdAppsPreviewsPreviewIdResponse200PreviewDeploymentType0 | None
    )
    expires_at: datetime.datetime | None
    hostname: None | str
    id: str
    link: GetSpacesSpaceIdAppsPreviewsPreviewIdResponse200PreviewLinkType0 | None
    pull_request_number: int | None
    pull_request_url: None | str
    ready_at: datetime.datetime | None
    ref: str
    ref_type: GetSpacesSpaceIdAppsPreviewsPreviewIdResponse200PreviewRefType
    status: GetSpacesSpaceIdAppsPreviewsPreviewIdResponse200PreviewStatus
    title: None | str

    def to_dict(self) -> dict[str, Any]:
        from ..models.get_spaces_space_id_apps_previews_preview_id_response_200_preview_deployment_type_0 import (
            GetSpacesSpaceIdAppsPreviewsPreviewIdResponse200PreviewDeploymentType0,
        )
        from ..models.get_spaces_space_id_apps_previews_preview_id_response_200_preview_link_type_0 import (
            GetSpacesSpaceIdAppsPreviewsPreviewIdResponse200PreviewLinkType0,
        )

        base_app_id: None | str
        base_app_id = self.base_app_id

        commit_sha: None | str
        commit_sha = self.commit_sha

        created_at = self.created_at.isoformat()

        deployment: dict[str, Any] | None
        if isinstance(
            self.deployment,
            GetSpacesSpaceIdAppsPreviewsPreviewIdResponse200PreviewDeploymentType0,
        ):
            deployment = self.deployment.to_dict()
        else:
            deployment = self.deployment

        expires_at: None | str
        if isinstance(self.expires_at, datetime.datetime):
            expires_at = self.expires_at.isoformat()
        else:
            expires_at = self.expires_at

        hostname: None | str
        hostname = self.hostname

        id = self.id

        link: dict[str, Any] | None
        if isinstance(
            self.link, GetSpacesSpaceIdAppsPreviewsPreviewIdResponse200PreviewLinkType0
        ):
            link = self.link.to_dict()
        else:
            link = self.link

        pull_request_number: int | None
        pull_request_number = self.pull_request_number

        pull_request_url: None | str
        pull_request_url = self.pull_request_url

        ready_at: None | str
        if isinstance(self.ready_at, datetime.datetime):
            ready_at = self.ready_at.isoformat()
        else:
            ready_at = self.ready_at

        ref = self.ref

        ref_type = self.ref_type.value

        status = self.status.value

        title: None | str
        title = self.title

        field_dict: dict[str, Any] = {}

        field_dict.update(
            {
                "baseAppId": base_app_id,
                "commitSha": commit_sha,
                "createdAt": created_at,
                "deployment": deployment,
                "expiresAt": expires_at,
                "hostname": hostname,
                "id": id,
                "link": link,
                "pullRequestNumber": pull_request_number,
                "pullRequestUrl": pull_request_url,
                "readyAt": ready_at,
                "ref": ref,
                "refType": ref_type,
                "status": status,
                "title": title,
            }
        )

        return field_dict

    @classmethod
    def from_dict(cls, src_dict: Mapping[str, Any]) -> Self:
        from ..models.get_spaces_space_id_apps_previews_preview_id_response_200_preview_deployment_type_0 import (
            GetSpacesSpaceIdAppsPreviewsPreviewIdResponse200PreviewDeploymentType0,
        )
        from ..models.get_spaces_space_id_apps_previews_preview_id_response_200_preview_link_type_0 import (
            GetSpacesSpaceIdAppsPreviewsPreviewIdResponse200PreviewLinkType0,
        )

        d = dict(src_dict)

        def _parse_base_app_id(data: object) -> None | str:
            if data is None:
                return data
            return cast(None | str, data)

        base_app_id = _parse_base_app_id(d.pop("baseAppId"))

        def _parse_commit_sha(data: object) -> None | str:
            if data is None:
                return data
            return cast(None | str, data)

        commit_sha = _parse_commit_sha(d.pop("commitSha"))

        created_at = isoparse(d.pop("createdAt"))

        def _parse_deployment(
            data: object,
        ) -> (
            GetSpacesSpaceIdAppsPreviewsPreviewIdResponse200PreviewDeploymentType0
            | None
        ):
            if data is None:
                return data
            try:
                if not isinstance(data, dict):
                    raise TypeError()
                deployment_type_0 = GetSpacesSpaceIdAppsPreviewsPreviewIdResponse200PreviewDeploymentType0.from_dict(
                    data
                )

                return deployment_type_0
            except (TypeError, ValueError, AttributeError, KeyError):
                pass
            return cast(
                GetSpacesSpaceIdAppsPreviewsPreviewIdResponse200PreviewDeploymentType0
                | None,
                data,
            )

        deployment = _parse_deployment(d.pop("deployment"))

        def _parse_expires_at(data: object) -> datetime.datetime | None:
            if data is None:
                return data
            try:
                if not isinstance(data, str):
                    raise TypeError()
                expires_at_type_0 = isoparse(data)

                return expires_at_type_0
            except (TypeError, ValueError, AttributeError, KeyError):
                pass
            return cast(datetime.datetime | None, data)

        expires_at = _parse_expires_at(d.pop("expiresAt"))

        def _parse_hostname(data: object) -> None | str:
            if data is None:
                return data
            return cast(None | str, data)

        hostname = _parse_hostname(d.pop("hostname"))

        id = d.pop("id")

        def _parse_link(
            data: object,
        ) -> GetSpacesSpaceIdAppsPreviewsPreviewIdResponse200PreviewLinkType0 | None:
            if data is None:
                return data
            try:
                if not isinstance(data, dict):
                    raise TypeError()
                link_type_0 = GetSpacesSpaceIdAppsPreviewsPreviewIdResponse200PreviewLinkType0.from_dict(
                    data
                )

                return link_type_0
            except (TypeError, ValueError, AttributeError, KeyError):
                pass
            return cast(
                GetSpacesSpaceIdAppsPreviewsPreviewIdResponse200PreviewLinkType0 | None,
                data,
            )

        link = _parse_link(d.pop("link"))

        def _parse_pull_request_number(data: object) -> int | None:
            if data is None:
                return data
            return cast(int | None, data)

        pull_request_number = _parse_pull_request_number(d.pop("pullRequestNumber"))

        def _parse_pull_request_url(data: object) -> None | str:
            if data is None:
                return data
            return cast(None | str, data)

        pull_request_url = _parse_pull_request_url(d.pop("pullRequestUrl"))

        def _parse_ready_at(data: object) -> datetime.datetime | None:
            if data is None:
                return data
            try:
                if not isinstance(data, str):
                    raise TypeError()
                ready_at_type_0 = isoparse(data)

                return ready_at_type_0
            except (TypeError, ValueError, AttributeError, KeyError):
                pass
            return cast(datetime.datetime | None, data)

        ready_at = _parse_ready_at(d.pop("readyAt"))

        ref = d.pop("ref")

        ref_type = GetSpacesSpaceIdAppsPreviewsPreviewIdResponse200PreviewRefType(
            d.pop("refType")
        )

        status = GetSpacesSpaceIdAppsPreviewsPreviewIdResponse200PreviewStatus(
            d.pop("status")
        )

        def _parse_title(data: object) -> None | str:
            if data is None:
                return data
            return cast(None | str, data)

        title = _parse_title(d.pop("title"))

        get_spaces_space_id_apps_previews_preview_id_response_200_preview = cls(
            base_app_id=base_app_id,
            commit_sha=commit_sha,
            created_at=created_at,
            deployment=deployment,
            expires_at=expires_at,
            hostname=hostname,
            id=id,
            link=link,
            pull_request_number=pull_request_number,
            pull_request_url=pull_request_url,
            ready_at=ready_at,
            ref=ref,
            ref_type=ref_type,
            status=status,
            title=title,
        )

        return get_spaces_space_id_apps_previews_preview_id_response_200_preview
