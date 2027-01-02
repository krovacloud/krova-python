from __future__ import annotations

from collections.abc import Mapping
from typing import TYPE_CHECKING, Any, Self, TypeVar, cast

from attrs import define as _attrs_define
from attrs import field as _attrs_field

from ..models.app_template_summary_kind import AppTemplateSummaryKind
from ..types import UNSET, Unset

if TYPE_CHECKING:
    from ..models.app_template_summary_cube_type_0 import AppTemplateSummaryCubeType0
    from ..models.app_template_summary_inputs_item import AppTemplateSummaryInputsItem
    from ..models.app_template_summary_requires import AppTemplateSummaryRequires
    from ..models.app_template_summary_services_item import (
        AppTemplateSummaryServicesItem,
    )
    from ..models.app_template_summary_shortfall_type_0 import (
        AppTemplateSummaryShortfallType0,
    )
    from ..models.app_template_summary_stack import AppTemplateSummaryStack


T = TypeVar("T", bound="AppTemplateSummary")


@_attrs_define
class AppTemplateSummary:
    """A published stack template summary: identity, category, required capacity against the workspace Cube, kind, service
    count and inputs. Secrets never appear; inputs carry required/secret/generated flags only.

        Example:
            {'category': 'tool', 'cube': {'diskGb': 20, 'ramMb': 4096, 'vcpus': 2}, 'fitsCurrentCube': True, 'heavy': False,
                'icon': '/app-templates/n8n.svg', 'inputs': [{'generated': False, 'key': 'admin_email', 'label': 'Admin email',
                'required': True, 'secret': False}], 'kind': 'services', 'name': 'n8n', 'requires': {'diskGb': 10, 'ramMb':
                2048, 'vcpu': 1}, 'serviceCount': 2, 'services': [{'engine': 'postgres', 'kind': 'database'}, {'kind': 'app'}],
                'shortfall': None, 'slug': 'n8n', 'summary': 'Self-hosted workflow automation.', 'tags': ['automation'],
                'version': 1}

        Attributes:
            category (str):
            cube (AppTemplateSummaryCubeType0 | None): The workspace Cube's sold size {vcpus, ramMb, diskGb}, or null when
                it has no Cube.
            fits_current_cube (bool):
            heavy (bool): True when the template needs a heavier Cube than the base block.
            icon (None | str):
            inputs (list[AppTemplateSummaryInputsItem]):
            kind (AppTemplateSummaryKind):
            name (str):
            requires (AppTemplateSummaryRequires):
            service_count (int):
            services (list[AppTemplateSummaryServicesItem]):
            shortfall (AppTemplateSummaryShortfallType0 | None): The extra {vcpu, ramMb, diskGb} needed beyond the current
                Cube, or null when it fits.
            slug (str):
            summary (str):
            tags (list[str]):
            version (int):
            stack (AppTemplateSummaryStack | Unset): Compose-stack summary: files, gateway, limits, serviceCount and
                services. Present only on compose-stack templates.
    """

    category: str
    cube: AppTemplateSummaryCubeType0 | None
    fits_current_cube: bool
    heavy: bool
    icon: None | str
    inputs: list[AppTemplateSummaryInputsItem]
    kind: AppTemplateSummaryKind
    name: str
    requires: AppTemplateSummaryRequires
    service_count: int
    services: list[AppTemplateSummaryServicesItem]
    shortfall: AppTemplateSummaryShortfallType0 | None
    slug: str
    summary: str
    tags: list[str]
    version: int
    stack: AppTemplateSummaryStack | Unset = UNSET
    additional_properties: dict[str, Any] = _attrs_field(init=False, factory=dict)

    def to_dict(self) -> dict[str, Any]:
        from ..models.app_template_summary_cube_type_0 import (
            AppTemplateSummaryCubeType0,
        )
        from ..models.app_template_summary_shortfall_type_0 import (
            AppTemplateSummaryShortfallType0,
        )

        category = self.category

        cube: dict[str, Any] | None
        if isinstance(self.cube, AppTemplateSummaryCubeType0):
            cube = self.cube.to_dict()
        else:
            cube = self.cube

        fits_current_cube = self.fits_current_cube

        heavy = self.heavy

        icon: None | str
        icon = self.icon

        inputs = []
        for inputs_item_data in self.inputs:
            inputs_item = inputs_item_data.to_dict()
            inputs.append(inputs_item)

        kind = self.kind.value

        name = self.name

        requires = self.requires.to_dict()

        service_count = self.service_count

        services = []
        for services_item_data in self.services:
            services_item = services_item_data.to_dict()
            services.append(services_item)

        shortfall: dict[str, Any] | None
        if isinstance(self.shortfall, AppTemplateSummaryShortfallType0):
            shortfall = self.shortfall.to_dict()
        else:
            shortfall = self.shortfall

        slug = self.slug

        summary = self.summary

        tags = self.tags

        version = self.version

        stack: dict[str, Any] | Unset = UNSET
        if not isinstance(self.stack, Unset):
            stack = self.stack.to_dict()

        field_dict: dict[str, Any] = {}
        field_dict.update(self.additional_properties)
        field_dict.update(
            {
                "category": category,
                "cube": cube,
                "fitsCurrentCube": fits_current_cube,
                "heavy": heavy,
                "icon": icon,
                "inputs": inputs,
                "kind": kind,
                "name": name,
                "requires": requires,
                "serviceCount": service_count,
                "services": services,
                "shortfall": shortfall,
                "slug": slug,
                "summary": summary,
                "tags": tags,
                "version": version,
            }
        )
        if stack is not UNSET:
            field_dict["stack"] = stack

        return field_dict

    @classmethod
    def from_dict(cls, src_dict: Mapping[str, Any]) -> Self:
        from ..models.app_template_summary_cube_type_0 import (
            AppTemplateSummaryCubeType0,
        )
        from ..models.app_template_summary_inputs_item import (
            AppTemplateSummaryInputsItem,
        )
        from ..models.app_template_summary_requires import AppTemplateSummaryRequires
        from ..models.app_template_summary_services_item import (
            AppTemplateSummaryServicesItem,
        )
        from ..models.app_template_summary_shortfall_type_0 import (
            AppTemplateSummaryShortfallType0,
        )
        from ..models.app_template_summary_stack import AppTemplateSummaryStack

        d = dict(src_dict)
        category = d.pop("category")

        def _parse_cube(data: object) -> AppTemplateSummaryCubeType0 | None:
            if data is None:
                return data
            try:
                if not isinstance(data, dict):
                    raise TypeError()
                cube_type_0 = AppTemplateSummaryCubeType0.from_dict(data)

                return cube_type_0
            except (TypeError, ValueError, AttributeError, KeyError):
                pass
            return cast(AppTemplateSummaryCubeType0 | None, data)

        cube = _parse_cube(d.pop("cube"))

        fits_current_cube = d.pop("fitsCurrentCube")

        heavy = d.pop("heavy")

        def _parse_icon(data: object) -> None | str:
            if data is None:
                return data
            return cast(None | str, data)

        icon = _parse_icon(d.pop("icon"))

        inputs = []
        _inputs = d.pop("inputs")
        for inputs_item_data in _inputs:
            inputs_item = AppTemplateSummaryInputsItem.from_dict(inputs_item_data)

            inputs.append(inputs_item)

        kind = AppTemplateSummaryKind(d.pop("kind"))

        name = d.pop("name")

        requires = AppTemplateSummaryRequires.from_dict(d.pop("requires"))

        service_count = d.pop("serviceCount")

        services = []
        _services = d.pop("services")
        for services_item_data in _services:
            services_item = AppTemplateSummaryServicesItem.from_dict(services_item_data)

            services.append(services_item)

        def _parse_shortfall(data: object) -> AppTemplateSummaryShortfallType0 | None:
            if data is None:
                return data
            try:
                if not isinstance(data, dict):
                    raise TypeError()
                shortfall_type_0 = AppTemplateSummaryShortfallType0.from_dict(data)

                return shortfall_type_0
            except (TypeError, ValueError, AttributeError, KeyError):
                pass
            return cast(AppTemplateSummaryShortfallType0 | None, data)

        shortfall = _parse_shortfall(d.pop("shortfall"))

        slug = d.pop("slug")

        summary = d.pop("summary")

        tags = cast(list[str], d.pop("tags"))

        version = d.pop("version")

        _stack = d.pop("stack", UNSET)
        stack: AppTemplateSummaryStack | Unset
        if isinstance(_stack, Unset):
            stack = UNSET
        else:
            stack = AppTemplateSummaryStack.from_dict(_stack)

        app_template_summary = cls(
            category=category,
            cube=cube,
            fits_current_cube=fits_current_cube,
            heavy=heavy,
            icon=icon,
            inputs=inputs,
            kind=kind,
            name=name,
            requires=requires,
            service_count=service_count,
            services=services,
            shortfall=shortfall,
            slug=slug,
            summary=summary,
            tags=tags,
            version=version,
            stack=stack,
        )

        app_template_summary.additional_properties = d
        return app_template_summary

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
