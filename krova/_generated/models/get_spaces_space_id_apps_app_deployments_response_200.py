from __future__ import annotations

from collections.abc import Mapping
from typing import TYPE_CHECKING, Any, Self, TypeVar, cast

from attrs import define as _attrs_define
from attrs import field as _attrs_field

if TYPE_CHECKING:
    from ..models.get_spaces_space_id_apps_app_deployments_response_200_items_item import (
        GetSpacesSpaceIdAppsAppDeploymentsResponse200ItemsItem,
    )


T = TypeVar("T", bound="GetSpacesSpaceIdAppsAppDeploymentsResponse200")


@_attrs_define
class GetSpacesSpaceIdAppsAppDeploymentsResponse200:
    """
    Example:
        {'items': [{'id': 'dep_1', 'appId': 'app_1', 'appName': 'atlas-web', 'status': 'succeeded', 'phase': None,
            'source': {'type': 'git', 'provider': 'github', 'owner': 'acme', 'repo': 'atlas-web', 'ref': 'main'}, 'message':
            None, 'createdAt': '2026-12-29T10:00:00.000Z', 'startedAt': '2026-12-29T10:00:02.000Z', 'finishedAt':
            '2026-12-29T10:01:44.000Z', 'servedProbeAt': '2026-12-29T10:01:42.000Z', 'durationMs': 102000, 'timings':
            {'queuedAt': '2026-12-29T10:00:00.000Z', 'startedAt': '2026-12-29T10:00:02.000Z', 'finishedAt':
            '2026-12-29T10:01:44.000Z', 'durationMs': 102000}, 'steps': [{'key': 'build', 'label': 'Build', 'state':
            'done'}, {'key': 'publish', 'label': 'Publish', 'state': 'done'}, {'key': 'start', 'label': 'Start', 'state':
            'done'}, {'key': 'verify', 'label': 'Verify', 'state': 'done'}, {'key': 'live', 'label': 'Live', 'state':
            'done'}], 'currentStep': None, 'failedStep': None, 'trigger': {'kind': 'auto_deploy', 'label': 'GitHub push',
            'repository': 'acme/atlas-web', 'branch': 'main', 'commit': 'c41f2ab9d8e7f6a5b4c3d2e1f0a9b8c7d6e5f4a3', 'via':
            'github'}, 'actor': {'kind': 'webhook', 'label': 'GitHub webhook', 'userId': None, 'name': None},
            'sourceDetail': {'kind': 'git', 'provider': 'github', 'repository': 'acme/atlas-web', 'branch': 'main',
            'commit': 'c41f2ab9d8e7f6a5b4c3d2e1f0a9b8c7d6e5f4a3', 'shortCommit': 'c41f2ab', 'image': None, 'digest': None,
            'shortDigest': None}, 'releaseId': 'rel_1', 'release': {'id': 'rel_1', 'number': 4821, 'imageDigest':
            'sha256:9c27f8d1e4a5b6c7d8e9f0a1b2c3d4e5f6a7b8c9d0e1f2a3b4c5d6e7f8a9b0c1', 'shortDigest': '9c27f8d1e4a5',
            'imageRef': 'registry.krova.cloud/apps/atlas-web', 'sourceCommit': 'c41f2ab9d8e7f6a5b4c3d2e1f0a9b8c7d6e5f4a3',
            'shortCommit': 'c41f2ab'}, 'releaseNumber': 4821, 'rollbackOf': None, 'attempt': 1, 'errorCode': None,
            'errorMessage': None, 'error': None, 'verify': {'state': 'passed', 'hostname': 'atlas-web.k3f9.a04.2sc.dev',
            'via': 'edge', 'attempts': 1, 'lastHttpStatus': 200, 'lastErrorCode': None, 'durationMs': 420}, 'verifyState':
            'passed', 'verifyHostname': 'atlas-web.k3f9.a04.2sc.dev', 'verifyVia': 'edge', 'verifyAttempts': 1,
            'verifyLastHttpStatus': 200, 'verifyLastErrorCode': None}], 'nextCursor': None}

    Attributes:
        items (list[GetSpacesSpaceIdAppsAppDeploymentsResponse200ItemsItem]):
        next_cursor (None | str):
    """

    items: list[GetSpacesSpaceIdAppsAppDeploymentsResponse200ItemsItem]
    next_cursor: None | str
    additional_properties: dict[str, Any] = _attrs_field(init=False, factory=dict)

    def to_dict(self) -> dict[str, Any]:
        items = []
        for items_item_data in self.items:
            items_item = items_item_data.to_dict()
            items.append(items_item)

        next_cursor: None | str
        next_cursor = self.next_cursor

        field_dict: dict[str, Any] = {}
        field_dict.update(self.additional_properties)
        field_dict.update(
            {
                "items": items,
                "nextCursor": next_cursor,
            }
        )

        return field_dict

    @classmethod
    def from_dict(cls, src_dict: Mapping[str, Any]) -> Self:
        from ..models.get_spaces_space_id_apps_app_deployments_response_200_items_item import (
            GetSpacesSpaceIdAppsAppDeploymentsResponse200ItemsItem,
        )

        d = dict(src_dict)
        items = []
        _items = d.pop("items")
        for items_item_data in _items:
            items_item = (
                GetSpacesSpaceIdAppsAppDeploymentsResponse200ItemsItem.from_dict(
                    items_item_data
                )
            )

            items.append(items_item)

        def _parse_next_cursor(data: object) -> None | str:
            if data is None:
                return data
            return cast(None | str, data)

        next_cursor = _parse_next_cursor(d.pop("nextCursor"))

        get_spaces_space_id_apps_app_deployments_response_200 = cls(
            items=items,
            next_cursor=next_cursor,
        )

        get_spaces_space_id_apps_app_deployments_response_200.additional_properties = d
        return get_spaces_space_id_apps_app_deployments_response_200

    @property
    def additional_keys(self) -> list[str]:
        return list(self.additional_properties.keys())

    def __getitem__(self, key: str) -> Any:
        return self.additional_properties[key]

    def __setitem__(self, key: str, value: Any) -> None:
        self.additional_properties[key] = value

    def __delitem__(self, key: str) -> None:
        del self.additional_properties[key]

    def __contains__(self, key: str) -> bool:
        return key in self.additional_properties
