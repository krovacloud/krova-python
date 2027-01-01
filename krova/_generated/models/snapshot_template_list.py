from __future__ import annotations

from collections.abc import Mapping
from typing import TYPE_CHECKING, Any, Self, TypeVar

from attrs import define as _attrs_define
from attrs import field as _attrs_field

if TYPE_CHECKING:
    from ..models.pagination import Pagination
    from ..models.snapshot import Snapshot


T = TypeVar("T", bound="SnapshotTemplateList")


@_attrs_define
class SnapshotTemplateList:
    """Legacy workspace template list: snapshot templates with `isTemplate` true plus pagination. App-platform workspaces
    receive `AppTemplateList` instead.

        Example:
            {'pagination': {'limit': 10, 'page': 1, 'total': 0, 'totalPages': 0}, 'templates': []}

        Attributes:
            pagination (Pagination):  Example: {'limit': 10, 'page': 1, 'total': 1, 'totalPages': 1}.
            templates (list[Snapshot]):
    """

    pagination: Pagination
    templates: list[Snapshot]
    additional_properties: dict[str, Any] = _attrs_field(init=False, factory=dict)

    def to_dict(self) -> dict[str, Any]:
        pagination = self.pagination.to_dict()

        templates = []
        for templates_item_data in self.templates:
            templates_item = templates_item_data.to_dict()
            templates.append(templates_item)

        field_dict: dict[str, Any] = {}
        field_dict.update(self.additional_properties)
        field_dict.update(
            {
                "pagination": pagination,
                "templates": templates,
            }
        )

        return field_dict

    @classmethod
    def from_dict(cls, src_dict: Mapping[str, Any]) -> Self:
        from ..models.pagination import Pagination
        from ..models.snapshot import Snapshot

        d = dict(src_dict)
        pagination = Pagination.from_dict(d.pop("pagination"))

        templates = []
        _templates = d.pop("templates")
        for templates_item_data in _templates:
            templates_item = Snapshot.from_dict(templates_item_data)

            templates.append(templates_item)

        snapshot_template_list = cls(
            pagination=pagination,
            templates=templates,
        )

        snapshot_template_list.additional_properties = d
        return snapshot_template_list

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
