from __future__ import annotations

from collections.abc import Mapping
from typing import TYPE_CHECKING, Any, Self, TypeVar, cast

from attrs import define as _attrs_define
from attrs import field as _attrs_field

if TYPE_CHECKING:
    from ..models.app_template_summary import AppTemplateSummary


T = TypeVar("T", bound="AppTemplateList")


@_attrs_define
class AppTemplateList:
    """The app-platform stack template catalogue page: `items` are AppTemplateSummary objects and `nextCursor` is null when
    no further page exists.

        Example:
            {'items': [{'category': 'tool', 'cube': {'diskGb': 20, 'ramMb': 4096, 'vcpus': 2}, 'fitsCurrentCube': True,
                'heavy': False, 'icon': '/app-templates/n8n.svg', 'inputs': [{'generated': False, 'key': 'admin_email', 'label':
                'Admin email', 'required': True, 'secret': False}], 'kind': 'services', 'name': 'n8n', 'requires': {'diskGb':
                10, 'ramMb': 2048, 'vcpu': 1}, 'serviceCount': 2, 'services': [{'engine': 'postgres', 'kind': 'database'},
                {'kind': 'app'}], 'shortfall': None, 'slug': 'n8n', 'summary': 'Self-hosted workflow automation.', 'tags':
                ['automation'], 'version': 1}], 'nextCursor': None}

        Attributes:
            items (list[AppTemplateSummary]):
            next_cursor (None | str):
    """

    items: list[AppTemplateSummary]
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
        from ..models.app_template_summary import AppTemplateSummary

        d = dict(src_dict)
        items = []
        _items = d.pop("items")
        for items_item_data in _items:
            items_item = AppTemplateSummary.from_dict(items_item_data)

            items.append(items_item)

        def _parse_next_cursor(data: object) -> None | str:
            if data is None:
                return data
            return cast(None | str, data)

        next_cursor = _parse_next_cursor(d.pop("nextCursor"))

        app_template_list = cls(
            items=items,
            next_cursor=next_cursor,
        )

        app_template_list.additional_properties = d
        return app_template_list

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
