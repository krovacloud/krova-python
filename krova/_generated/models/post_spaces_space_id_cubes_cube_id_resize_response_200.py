from __future__ import annotations

import datetime
from collections.abc import Mapping
from typing import TYPE_CHECKING, Any, Self, TypeVar, cast

from attrs import define as _attrs_define
from attrs import field as _attrs_field
from dateutil.parser import isoparse

from ..models.post_spaces_space_id_cubes_cube_id_resize_response_200_state import (
    PostSpacesSpaceIdCubesCubeIdResizeResponse200State,
)
from ..types import UNSET, Unset

if TYPE_CHECKING:
    from ..models.post_spaces_space_id_cubes_cube_id_resize_response_200_previous import (
        PostSpacesSpaceIdCubesCubeIdResizeResponse200Previous,
    )
    from ..models.post_spaces_space_id_cubes_cube_id_resize_response_200_requested import (
        PostSpacesSpaceIdCubesCubeIdResizeResponse200Requested,
    )


T = TypeVar("T", bound="PostSpacesSpaceIdCubesCubeIdResizeResponse200")


@_attrs_define
class PostSpacesSpaceIdCubesCubeIdResizeResponse200:
    """
    Example:
        {'success': True, 'state': 'queued', 'jobId': 'p3k8w1x7ma9s2dhq4vnz6tbe', 'isLive': False, 'requiresRestart':
            True, 'previous': {'vcpu': 1, 'ramGb': 1, 'diskGb': 5}, 'requested': {'vcpu': 4, 'ramGb': 8, 'diskGb': 40}}

    Attributes:
        success (bool):
        state (PostSpacesSpaceIdCubesCubeIdResizeResponse200State): `scheduled` is a monthly Cube made smaller: nothing
            is queued until the cycle ends.
        job_id (None | str): Null when `state` is `scheduled`.
        is_live (bool): True when the resize is applied with no restart.
        requires_restart (bool): The inverse of `isLive`.
        previous (PostSpacesSpaceIdCubesCubeIdResizeResponse200Previous):
        requested (PostSpacesSpaceIdCubesCubeIdResizeResponse200Requested):
        scheduled_for (datetime.datetime | Unset): When `state` is `scheduled`: the end of the paid cycle, when the
            smaller size and price take effect.
    """

    success: bool
    state: PostSpacesSpaceIdCubesCubeIdResizeResponse200State
    job_id: None | str
    is_live: bool
    requires_restart: bool
    previous: PostSpacesSpaceIdCubesCubeIdResizeResponse200Previous
    requested: PostSpacesSpaceIdCubesCubeIdResizeResponse200Requested
    scheduled_for: datetime.datetime | Unset = UNSET
    additional_properties: dict[str, Any] = _attrs_field(init=False, factory=dict)

    def to_dict(self) -> dict[str, Any]:
        success = self.success

        state = self.state.value

        job_id: None | str
        job_id = self.job_id

        is_live = self.is_live

        requires_restart = self.requires_restart

        previous = self.previous.to_dict()

        requested = self.requested.to_dict()

        scheduled_for: str | Unset = UNSET
        if not isinstance(self.scheduled_for, Unset):
            scheduled_for = self.scheduled_for.isoformat()

        field_dict: dict[str, Any] = {}
        field_dict.update(self.additional_properties)
        field_dict.update(
            {
                "success": success,
                "state": state,
                "jobId": job_id,
                "isLive": is_live,
                "requiresRestart": requires_restart,
                "previous": previous,
                "requested": requested,
            }
        )
        if scheduled_for is not UNSET:
            field_dict["scheduledFor"] = scheduled_for

        return field_dict

    @classmethod
    def from_dict(cls, src_dict: Mapping[str, Any]) -> Self:
        from ..models.post_spaces_space_id_cubes_cube_id_resize_response_200_previous import (
            PostSpacesSpaceIdCubesCubeIdResizeResponse200Previous,
        )
        from ..models.post_spaces_space_id_cubes_cube_id_resize_response_200_requested import (
            PostSpacesSpaceIdCubesCubeIdResizeResponse200Requested,
        )

        d = dict(src_dict)
        success = d.pop("success")

        state = PostSpacesSpaceIdCubesCubeIdResizeResponse200State(d.pop("state"))

        def _parse_job_id(data: object) -> None | str:
            if data is None:
                return data
            return cast(None | str, data)

        job_id = _parse_job_id(d.pop("jobId"))

        is_live = d.pop("isLive")

        requires_restart = d.pop("requiresRestart")

        previous = PostSpacesSpaceIdCubesCubeIdResizeResponse200Previous.from_dict(
            d.pop("previous")
        )

        requested = PostSpacesSpaceIdCubesCubeIdResizeResponse200Requested.from_dict(
            d.pop("requested")
        )

        _scheduled_for = d.pop("scheduledFor", UNSET)
        scheduled_for: datetime.datetime | Unset
        if isinstance(_scheduled_for, Unset):
            scheduled_for = UNSET
        else:
            scheduled_for = isoparse(_scheduled_for)

        post_spaces_space_id_cubes_cube_id_resize_response_200 = cls(
            success=success,
            state=state,
            job_id=job_id,
            is_live=is_live,
            requires_restart=requires_restart,
            previous=previous,
            requested=requested,
            scheduled_for=scheduled_for,
        )

        post_spaces_space_id_cubes_cube_id_resize_response_200.additional_properties = d
        return post_spaces_space_id_cubes_cube_id_resize_response_200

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
