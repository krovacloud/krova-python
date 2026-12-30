from __future__ import annotations

from collections.abc import Mapping
from typing import TYPE_CHECKING, Any, Self, TypeVar, cast

from attrs import define as _attrs_define
from attrs import field as _attrs_field

if TYPE_CHECKING:
    from ..models.get_spaces_space_id_deployments_deployment_id_logs_response_200_lines_item import (
        GetSpacesSpaceIdDeploymentsDeploymentIdLogsResponse200LinesItem,
    )


T = TypeVar("T", bound="GetSpacesSpaceIdDeploymentsDeploymentIdLogsResponse200")


@_attrs_define
class GetSpacesSpaceIdDeploymentsDeploymentIdLogsResponse200:
    """
    Example:
        {'deploymentId': 'dep_1', 'lines': [{'line': 1, 'at': '2026-12-29T10:00:00.000Z', 'stream': 'system', 'text':
            'Building image', 'stage': 'build'}], 'nextLine': 2, 'oldestLine': 1, 'newestLine': 1, 'maxLine': 1, 'reset':
            False, 'truncated': False, 'done': False, 'retentionHours': None}

    Attributes:
        deployment_id (str):
        lines (list[GetSpacesSpaceIdDeploymentsDeploymentIdLogsResponse200LinesItem]):
        next_line (int):
        oldest_line (int):
        newest_line (int):
        max_line (int):
        reset (bool):
        truncated (bool):
        done (bool):
        retention_hours (float | None):
    """

    deployment_id: str
    lines: list[GetSpacesSpaceIdDeploymentsDeploymentIdLogsResponse200LinesItem]
    next_line: int
    oldest_line: int
    newest_line: int
    max_line: int
    reset: bool
    truncated: bool
    done: bool
    retention_hours: float | None
    additional_properties: dict[str, Any] = _attrs_field(init=False, factory=dict)

    def to_dict(self) -> dict[str, Any]:
        deployment_id = self.deployment_id

        lines = []
        for lines_item_data in self.lines:
            lines_item = lines_item_data.to_dict()
            lines.append(lines_item)

        next_line = self.next_line

        oldest_line = self.oldest_line

        newest_line = self.newest_line

        max_line = self.max_line

        reset = self.reset

        truncated = self.truncated

        done = self.done

        retention_hours: float | None
        retention_hours = self.retention_hours

        field_dict: dict[str, Any] = {}
        field_dict.update(self.additional_properties)
        field_dict.update(
            {
                "deploymentId": deployment_id,
                "lines": lines,
                "nextLine": next_line,
                "oldestLine": oldest_line,
                "newestLine": newest_line,
                "maxLine": max_line,
                "reset": reset,
                "truncated": truncated,
                "done": done,
                "retentionHours": retention_hours,
            }
        )

        return field_dict

    @classmethod
    def from_dict(cls, src_dict: Mapping[str, Any]) -> Self:
        from ..models.get_spaces_space_id_deployments_deployment_id_logs_response_200_lines_item import (
            GetSpacesSpaceIdDeploymentsDeploymentIdLogsResponse200LinesItem,
        )

        d = dict(src_dict)
        deployment_id = d.pop("deploymentId")

        lines = []
        _lines = d.pop("lines")
        for lines_item_data in _lines:
            lines_item = GetSpacesSpaceIdDeploymentsDeploymentIdLogsResponse200LinesItem.from_dict(
                lines_item_data
            )

            lines.append(lines_item)

        next_line = d.pop("nextLine")

        oldest_line = d.pop("oldestLine")

        newest_line = d.pop("newestLine")

        max_line = d.pop("maxLine")

        reset = d.pop("reset")

        truncated = d.pop("truncated")

        done = d.pop("done")

        def _parse_retention_hours(data: object) -> float | None:
            if data is None:
                return data
            return cast(float | None, data)

        retention_hours = _parse_retention_hours(d.pop("retentionHours"))

        get_spaces_space_id_deployments_deployment_id_logs_response_200 = cls(
            deployment_id=deployment_id,
            lines=lines,
            next_line=next_line,
            oldest_line=oldest_line,
            newest_line=newest_line,
            max_line=max_line,
            reset=reset,
            truncated=truncated,
            done=done,
            retention_hours=retention_hours,
        )

        get_spaces_space_id_deployments_deployment_id_logs_response_200.additional_properties = d
        return get_spaces_space_id_deployments_deployment_id_logs_response_200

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
