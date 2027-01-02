from __future__ import annotations

from collections.abc import Mapping
from typing import TYPE_CHECKING, Any, Self, TypeVar, cast

from attrs import define as _attrs_define
from attrs import field as _attrs_field

from ..models.app_template_detail_kind import AppTemplateDetailKind
from ..types import UNSET, Unset

if TYPE_CHECKING:
    from ..models.app_template_detail_cube_type_0 import AppTemplateDetailCubeType0
    from ..models.app_template_detail_inputs_item import AppTemplateDetailInputsItem
    from ..models.app_template_detail_links_type_0_item import (
        AppTemplateDetailLinksType0Item,
    )
    from ..models.app_template_detail_ready_for_cube import (
        AppTemplateDetailReadyForCube,
    )
    from ..models.app_template_detail_requires import AppTemplateDetailRequires
    from ..models.app_template_detail_services_item import AppTemplateDetailServicesItem
    from ..models.app_template_detail_shortfall_type_0 import (
        AppTemplateDetailShortfallType0,
    )
    from ..models.app_template_detail_stack import AppTemplateDetailStack


T = TypeVar("T", bound="AppTemplateDetail")


@_attrs_define
class AppTemplateDetail:
    """A stack template detail: every summary field plus description, license, links, screenshots, source, readyForCube and
    the full service definitions (limits and env key names only; never secrets).

        Example:
            {'category': 'tool', 'cube': {'diskGb': 20, 'ramMb': 4096, 'vcpus': 2}, 'description': 'Self-hosted workflow
                automation with a linked Postgres database.', 'fitsCurrentCube': True, 'heavy': False, 'icon': '/app-
                templates/n8n.svg', 'inputs': [{'generated': False, 'key': 'admin_email', 'label': 'Admin email', 'required':
                True, 'secret': False}], 'kind': 'services', 'license': 'Sustainable Use License', 'links': [{'label': 'Docs',
                'url': 'https://docs.n8n.io/'}], 'name': 'n8n', 'readyForCube': {'cube': {'diskGb': 20, 'ramMb': 4096, 'vcpus':
                2}, 'fits': True, 'reasons': [], 'requires': {'diskGb': 10, 'ramMb': 2048, 'vcpu': 1}}, 'requires': {'diskGb':
                10, 'ramMb': 2048, 'vcpu': 1}, 'screenshots': [], 'serviceCount': 2, 'services': [{'engine': 'postgres', 'kind':
                'database'}, {'kind': 'app'}], 'shortfall': None, 'slug': 'n8n', 'source': 'built_in', 'summary': 'Self-hosted
                workflow automation.', 'tags': ['automation'], 'version': 1}

        Attributes:
            category (str):
            cube (AppTemplateDetailCubeType0 | None): The workspace Cube's sold size {vcpus, ramMb, diskGb}, or null when it
                has no Cube.
            description (None | str):
            fits_current_cube (bool):
            heavy (bool): True when the template needs a heavier Cube than the base block.
            icon (None | str):
            inputs (list[AppTemplateDetailInputsItem]):
            kind (AppTemplateDetailKind):
            license_ (None | str):
            links (list[AppTemplateDetailLinksType0Item] | None):
            name (str):
            ready_for_cube (AppTemplateDetailReadyForCube):
            requires (AppTemplateDetailRequires):
            screenshots (list[str]):
            service_count (int):
            services (list[AppTemplateDetailServicesItem]):
            shortfall (AppTemplateDetailShortfallType0 | None): The extra {vcpu, ramMb, diskGb} needed beyond the current
                Cube, or null when it fits.
            slug (str):
            source (str):
            summary (str):
            tags (list[str]):
            version (int):
            stack (AppTemplateDetailStack | Unset): Compose-stack summary: files, gateway, limits, serviceCount and
                services. Present only on compose-stack templates.
    """

    category: str
    cube: AppTemplateDetailCubeType0 | None
    description: None | str
    fits_current_cube: bool
    heavy: bool
    icon: None | str
    inputs: list[AppTemplateDetailInputsItem]
    kind: AppTemplateDetailKind
    license_: None | str
    links: list[AppTemplateDetailLinksType0Item] | None
    name: str
    ready_for_cube: AppTemplateDetailReadyForCube
    requires: AppTemplateDetailRequires
    screenshots: list[str]
    service_count: int
    services: list[AppTemplateDetailServicesItem]
    shortfall: AppTemplateDetailShortfallType0 | None
    slug: str
    source: str
    summary: str
    tags: list[str]
    version: int
    stack: AppTemplateDetailStack | Unset = UNSET
    additional_properties: dict[str, Any] = _attrs_field(init=False, factory=dict)

    def to_dict(self) -> dict[str, Any]:
        from ..models.app_template_detail_cube_type_0 import AppTemplateDetailCubeType0
        from ..models.app_template_detail_shortfall_type_0 import (
            AppTemplateDetailShortfallType0,
        )

        category = self.category

        cube: dict[str, Any] | None
        if isinstance(self.cube, AppTemplateDetailCubeType0):
            cube = self.cube.to_dict()
        else:
            cube = self.cube

        description: None | str
        description = self.description

        fits_current_cube = self.fits_current_cube

        heavy = self.heavy

        icon: None | str
        icon = self.icon

        inputs = []
        for inputs_item_data in self.inputs:
            inputs_item = inputs_item_data.to_dict()
            inputs.append(inputs_item)

        kind = self.kind.value

        license_: None | str
        license_ = self.license_

        links: list[dict[str, Any]] | None
        if isinstance(self.links, list):
            links = []
            for links_type_0_item_data in self.links:
                links_type_0_item = links_type_0_item_data.to_dict()
                links.append(links_type_0_item)

        else:
            links = self.links

        name = self.name

        ready_for_cube = self.ready_for_cube.to_dict()

        requires = self.requires.to_dict()

        screenshots = self.screenshots

        service_count = self.service_count

        services = []
        for services_item_data in self.services:
            services_item = services_item_data.to_dict()
            services.append(services_item)

        shortfall: dict[str, Any] | None
        if isinstance(self.shortfall, AppTemplateDetailShortfallType0):
            shortfall = self.shortfall.to_dict()
        else:
            shortfall = self.shortfall

        slug = self.slug

        source = self.source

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
                "description": description,
                "fitsCurrentCube": fits_current_cube,
                "heavy": heavy,
                "icon": icon,
                "inputs": inputs,
                "kind": kind,
                "license": license_,
                "links": links,
                "name": name,
                "readyForCube": ready_for_cube,
                "requires": requires,
                "screenshots": screenshots,
                "serviceCount": service_count,
                "services": services,
                "shortfall": shortfall,
                "slug": slug,
                "source": source,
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
        from ..models.app_template_detail_cube_type_0 import AppTemplateDetailCubeType0
        from ..models.app_template_detail_inputs_item import AppTemplateDetailInputsItem
        from ..models.app_template_detail_links_type_0_item import (
            AppTemplateDetailLinksType0Item,
        )
        from ..models.app_template_detail_ready_for_cube import (
            AppTemplateDetailReadyForCube,
        )
        from ..models.app_template_detail_requires import AppTemplateDetailRequires
        from ..models.app_template_detail_services_item import (
            AppTemplateDetailServicesItem,
        )
        from ..models.app_template_detail_shortfall_type_0 import (
            AppTemplateDetailShortfallType0,
        )
        from ..models.app_template_detail_stack import AppTemplateDetailStack

        d = dict(src_dict)
        category = d.pop("category")

        def _parse_cube(data: object) -> AppTemplateDetailCubeType0 | None:
            if data is None:
                return data
            try:
                if not isinstance(data, dict):
                    raise TypeError()
                cube_type_0 = AppTemplateDetailCubeType0.from_dict(data)

                return cube_type_0
            except (TypeError, ValueError, AttributeError, KeyError):
                pass
            return cast(AppTemplateDetailCubeType0 | None, data)

        cube = _parse_cube(d.pop("cube"))

        def _parse_description(data: object) -> None | str:
            if data is None:
                return data
            return cast(None | str, data)

        description = _parse_description(d.pop("description"))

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
            inputs_item = AppTemplateDetailInputsItem.from_dict(inputs_item_data)

            inputs.append(inputs_item)

        kind = AppTemplateDetailKind(d.pop("kind"))

        def _parse_license_(data: object) -> None | str:
            if data is None:
                return data
            return cast(None | str, data)

        license_ = _parse_license_(d.pop("license"))

        def _parse_links(data: object) -> list[AppTemplateDetailLinksType0Item] | None:
            if data is None:
                return data
            try:
                if not isinstance(data, list):
                    raise TypeError()
                links_type_0 = []
                _links_type_0 = data
                for links_type_0_item_data in _links_type_0:
                    links_type_0_item = AppTemplateDetailLinksType0Item.from_dict(
                        links_type_0_item_data
                    )

                    links_type_0.append(links_type_0_item)

                return links_type_0
            except (TypeError, ValueError, AttributeError, KeyError):
                pass
            return cast(list[AppTemplateDetailLinksType0Item] | None, data)

        links = _parse_links(d.pop("links"))

        name = d.pop("name")

        ready_for_cube = AppTemplateDetailReadyForCube.from_dict(d.pop("readyForCube"))

        requires = AppTemplateDetailRequires.from_dict(d.pop("requires"))

        screenshots = cast(list[str], d.pop("screenshots"))

        service_count = d.pop("serviceCount")

        services = []
        _services = d.pop("services")
        for services_item_data in _services:
            services_item = AppTemplateDetailServicesItem.from_dict(services_item_data)

            services.append(services_item)

        def _parse_shortfall(data: object) -> AppTemplateDetailShortfallType0 | None:
            if data is None:
                return data
            try:
                if not isinstance(data, dict):
                    raise TypeError()
                shortfall_type_0 = AppTemplateDetailShortfallType0.from_dict(data)

                return shortfall_type_0
            except (TypeError, ValueError, AttributeError, KeyError):
                pass
            return cast(AppTemplateDetailShortfallType0 | None, data)

        shortfall = _parse_shortfall(d.pop("shortfall"))

        slug = d.pop("slug")

        source = d.pop("source")

        summary = d.pop("summary")

        tags = cast(list[str], d.pop("tags"))

        version = d.pop("version")

        _stack = d.pop("stack", UNSET)
        stack: AppTemplateDetailStack | Unset
        if isinstance(_stack, Unset):
            stack = UNSET
        else:
            stack = AppTemplateDetailStack.from_dict(_stack)

        app_template_detail = cls(
            category=category,
            cube=cube,
            description=description,
            fits_current_cube=fits_current_cube,
            heavy=heavy,
            icon=icon,
            inputs=inputs,
            kind=kind,
            license_=license_,
            links=links,
            name=name,
            ready_for_cube=ready_for_cube,
            requires=requires,
            screenshots=screenshots,
            service_count=service_count,
            services=services,
            shortfall=shortfall,
            slug=slug,
            source=source,
            summary=summary,
            tags=tags,
            version=version,
            stack=stack,
        )

        app_template_detail.additional_properties = d
        return app_template_detail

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
