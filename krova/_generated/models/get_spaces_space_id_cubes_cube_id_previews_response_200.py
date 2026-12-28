from __future__ import annotations

from collections.abc import Mapping
from typing import TYPE_CHECKING, Any, Self, TypeVar

from attrs import define as _attrs_define
from attrs import field as _attrs_field

if TYPE_CHECKING:
    from ..models.pagination import Pagination
    from ..models.preview import Preview


T = TypeVar("T", bound="GetSpacesSpaceIdCubesCubeIdPreviewsResponse200")


@_attrs_define
class GetSpacesSpaceIdCubesCubeIdPreviewsResponse200:
    """
    Attributes:
        previews (list[Preview]):
        pagination (Pagination):  Example: {'page': 1, 'limit': 10, 'total': 1, 'totalPages': 1}.
    """

    previews: list[Preview]
    pagination: Pagination
    additional_properties: dict[str, Any] = _attrs_field(init=False, factory=dict)

    def to_dict(self) -> dict[str, Any]:
        previews = []
        for previews_item_data in self.previews:
            previews_item = previews_item_data.to_dict()
            previews.append(previews_item)

        pagination = self.pagination.to_dict()

        field_dict: dict[str, Any] = {}
        field_dict.update(self.additional_properties)
        field_dict.update(
            {
                "previews": previews,
                "pagination": pagination,
            }
        )

        return field_dict

    @classmethod
    def from_dict(cls, src_dict: Mapping[str, Any]) -> Self:
        from ..models.pagination import Pagination
        from ..models.preview import Preview

        d = dict(src_dict)
        previews = []
        _previews = d.pop("previews")
        for previews_item_data in _previews:
            previews_item = Preview.from_dict(previews_item_data)

            previews.append(previews_item)

        pagination = Pagination.from_dict(d.pop("pagination"))

        get_spaces_space_id_cubes_cube_id_previews_response_200 = cls(
            previews=previews,
            pagination=pagination,
        )

        get_spaces_space_id_cubes_cube_id_previews_response_200.additional_properties = d
        return get_spaces_space_id_cubes_cube_id_previews_response_200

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
