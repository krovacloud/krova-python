from __future__ import annotations

from collections.abc import Mapping
from typing import Any, Self, TypeVar

from attrs import define as _attrs_define
from attrs import field as _attrs_field

T = TypeVar("T", bound="PostSpacesSpaceIdCubesCubeIdRestartResponse200")


@_attrs_define
class PostSpacesSpaceIdCubesCubeIdRestartResponse200:
    """
    Example:
        {'success': True, 'jobId': 'p3k8w1x7ma9s2dhq4vnz6tbe'}

    Attributes:
        success (bool):
        job_id (str): The id of the queued restart job.
    """

    success: bool
    job_id: str
    additional_properties: dict[str, Any] = _attrs_field(init=False, factory=dict)

    def to_dict(self) -> dict[str, Any]:
        success = self.success

        job_id = self.job_id

        field_dict: dict[str, Any] = {}
        field_dict.update(self.additional_properties)
        field_dict.update(
            {
                "success": success,
                "jobId": job_id,
            }
        )

        return field_dict

    @classmethod
    def from_dict(cls, src_dict: Mapping[str, Any]) -> Self:
        d = dict(src_dict)
        success = d.pop("success")

        job_id = d.pop("jobId")

        post_spaces_space_id_cubes_cube_id_restart_response_200 = cls(
            success=success,
            job_id=job_id,
        )

        post_spaces_space_id_cubes_cube_id_restart_response_200.additional_properties = d
        return post_spaces_space_id_cubes_cube_id_restart_response_200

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
