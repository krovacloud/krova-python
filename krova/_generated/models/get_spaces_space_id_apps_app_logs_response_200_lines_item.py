from __future__ import annotations

from collections.abc import Mapping
from typing import Any, Self, TypeVar, cast

from attrs import define as _attrs_define
from attrs import field as _attrs_field

from ..models.get_spaces_space_id_apps_app_logs_response_200_lines_item_stage import (
    GetSpacesSpaceIdAppsAppLogsResponse200LinesItemStage,
)
from ..models.get_spaces_space_id_apps_app_logs_response_200_lines_item_stream import (
    GetSpacesSpaceIdAppsAppLogsResponse200LinesItemStream,
)
from ..types import UNSET, Unset

T = TypeVar("T", bound="GetSpacesSpaceIdAppsAppLogsResponse200LinesItem")


@_attrs_define
class GetSpacesSpaceIdAppsAppLogsResponse200LinesItem:
    """
    Attributes:
        at (None | str):
        line (int):
        stream (GetSpacesSpaceIdAppsAppLogsResponse200LinesItemStream):
        text (str):
        phase (str | Unset):
        service (str | Unset):
        stage (GetSpacesSpaceIdAppsAppLogsResponse200LinesItemStage | Unset):
    """

    at: None | str
    line: int
    stream: GetSpacesSpaceIdAppsAppLogsResponse200LinesItemStream
    text: str
    phase: str | Unset = UNSET
    service: str | Unset = UNSET
    stage: GetSpacesSpaceIdAppsAppLogsResponse200LinesItemStage | Unset = UNSET
    additional_properties: dict[str, Any] = _attrs_field(init=False, factory=dict)

    def to_dict(self) -> dict[str, Any]:
        at: None | str
        at = self.at

        line = self.line

        stream = self.stream.value

        text = self.text

        phase = self.phase

        service = self.service

        stage: str | Unset = UNSET
        if not isinstance(self.stage, Unset):
            stage = self.stage.value

        field_dict: dict[str, Any] = {}
        field_dict.update(self.additional_properties)
        field_dict.update(
            {
                "at": at,
                "line": line,
                "stream": stream,
                "text": text,
            }
        )
        if phase is not UNSET:
            field_dict["phase"] = phase
        if service is not UNSET:
            field_dict["service"] = service
        if stage is not UNSET:
            field_dict["stage"] = stage

        return field_dict

    @classmethod
    def from_dict(cls, src_dict: Mapping[str, Any]) -> Self:
        d = dict(src_dict)

        def _parse_at(data: object) -> None | str:
            if data is None:
                return data
            return cast(None | str, data)

        at = _parse_at(d.pop("at"))

        line = d.pop("line")

        stream = GetSpacesSpaceIdAppsAppLogsResponse200LinesItemStream(d.pop("stream"))

        text = d.pop("text")

        phase = d.pop("phase", UNSET)

        service = d.pop("service", UNSET)

        _stage = d.pop("stage", UNSET)
        stage: GetSpacesSpaceIdAppsAppLogsResponse200LinesItemStage | Unset
        if isinstance(_stage, Unset):
            stage = UNSET
        else:
            stage = GetSpacesSpaceIdAppsAppLogsResponse200LinesItemStage(_stage)

        get_spaces_space_id_apps_app_logs_response_200_lines_item = cls(
            at=at,
            line=line,
            stream=stream,
            text=text,
            phase=phase,
            service=service,
            stage=stage,
        )

        get_spaces_space_id_apps_app_logs_response_200_lines_item.additional_properties = d
        return get_spaces_space_id_apps_app_logs_response_200_lines_item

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
