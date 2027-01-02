from __future__ import annotations

import datetime
from collections.abc import Mapping
from typing import TYPE_CHECKING, Any, Self, TypeVar, cast

from attrs import define as _attrs_define
from attrs import field as _attrs_field
from dateutil.parser import isoparse

from ..models.space_product_mode import SpaceProductMode
from ..types import UNSET, Unset

if TYPE_CHECKING:
    from ..models.pool import Pool
    from ..models.space_api_key_type_0 import SpaceApiKeyType0
    from ..models.space_cube_type_0 import SpaceCubeType0
    from ..models.space_plan_type_0 import SpacePlanType0


T = TypeVar("T", bound="Space")


@_attrs_define
class Space:
    """
    Example:
        {'apiKey': {'expiresAt': None, 'name': 'ci'}, 'createdAt': '2026-01-01T00:00:00Z', 'cube': None, 'id':
            'ck9w3p0n5h2rj8t4yq6dbxe7', 'name': 'Personal', 'plan': None, 'pool': None, 'productMode': 'legacy', 'tier':
            'cube_lite'}

    Attributes:
        created_at (datetime.datetime):
        cube (None | SpaceCubeType0): The workspace's base Cube in app-platform mode, or null when it has none. `sold`
            is the Cube's currently allocated size.
        id (str):
        name (str):
        product_mode (SpaceProductMode): The workspace product mode: `legacy` for the original Cube product, or
            `app_platform` for Krova Apps. `cube` carries the workspace's base Cube in app-platform mode.
        tier (None | str): The plan slug. Null for a space with no plan once the Sandbox Pool has launched.
        api_key (None | SpaceApiKeyType0 | Unset): The API key this request authenticated with, or null when an OAuth
            access token did.
        plan (None | SpacePlanType0 | Unset): The space's Cube plan, or null when it is not on one. `tier` is unchanged
            and still the plan slug.
        pool (None | Pool | Unset): The space's Sandbox Pool, or null when it has none. It is separate from `plan`: a
            plan gives credit and features, never a pool and never a disk. Left out for an API key limited to one Cube,
            which sees only the plan's identity.
    """

    created_at: datetime.datetime
    cube: None | SpaceCubeType0
    id: str
    name: str
    product_mode: SpaceProductMode
    tier: None | str
    api_key: None | SpaceApiKeyType0 | Unset = UNSET
    plan: None | SpacePlanType0 | Unset = UNSET
    pool: None | Pool | Unset = UNSET
    additional_properties: dict[str, Any] = _attrs_field(init=False, factory=dict)

    def to_dict(self) -> dict[str, Any]:
        from ..models.pool import Pool
        from ..models.space_api_key_type_0 import SpaceApiKeyType0
        from ..models.space_cube_type_0 import SpaceCubeType0
        from ..models.space_plan_type_0 import SpacePlanType0

        created_at = self.created_at.isoformat()

        cube: dict[str, Any] | None
        if isinstance(self.cube, SpaceCubeType0):
            cube = self.cube.to_dict()
        else:
            cube = self.cube

        id = self.id

        name = self.name

        product_mode = self.product_mode.value

        tier: None | str
        tier = self.tier

        api_key: dict[str, Any] | None | Unset
        if isinstance(self.api_key, Unset):
            api_key = UNSET
        elif isinstance(self.api_key, SpaceApiKeyType0):
            api_key = self.api_key.to_dict()
        else:
            api_key = self.api_key

        plan: dict[str, Any] | None | Unset
        if isinstance(self.plan, Unset):
            plan = UNSET
        elif isinstance(self.plan, SpacePlanType0):
            plan = self.plan.to_dict()
        else:
            plan = self.plan

        pool: dict[str, Any] | None | Unset
        if isinstance(self.pool, Unset):
            pool = UNSET
        elif isinstance(self.pool, Pool):
            pool = self.pool.to_dict()
        else:
            pool = self.pool

        field_dict: dict[str, Any] = {}
        field_dict.update(self.additional_properties)
        field_dict.update(
            {
                "createdAt": created_at,
                "cube": cube,
                "id": id,
                "name": name,
                "productMode": product_mode,
                "tier": tier,
            }
        )
        if api_key is not UNSET:
            field_dict["apiKey"] = api_key
        if plan is not UNSET:
            field_dict["plan"] = plan
        if pool is not UNSET:
            field_dict["pool"] = pool

        return field_dict

    @classmethod
    def from_dict(cls, src_dict: Mapping[str, Any]) -> Self:
        from ..models.pool import Pool
        from ..models.space_api_key_type_0 import SpaceApiKeyType0
        from ..models.space_cube_type_0 import SpaceCubeType0
        from ..models.space_plan_type_0 import SpacePlanType0

        d = dict(src_dict)
        created_at = isoparse(d.pop("createdAt"))

        def _parse_cube(data: object) -> None | SpaceCubeType0:
            if data is None:
                return data
            try:
                if not isinstance(data, dict):
                    raise TypeError()
                cube_type_0 = SpaceCubeType0.from_dict(data)

                return cube_type_0
            except (TypeError, ValueError, AttributeError, KeyError):
                pass
            return cast(None | SpaceCubeType0, data)

        cube = _parse_cube(d.pop("cube"))

        id = d.pop("id")

        name = d.pop("name")

        product_mode = SpaceProductMode(d.pop("productMode"))

        def _parse_tier(data: object) -> None | str:
            if data is None:
                return data
            return cast(None | str, data)

        tier = _parse_tier(d.pop("tier"))

        def _parse_api_key(data: object) -> None | SpaceApiKeyType0 | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            try:
                if not isinstance(data, dict):
                    raise TypeError()
                api_key_type_0 = SpaceApiKeyType0.from_dict(data)

                return api_key_type_0
            except (TypeError, ValueError, AttributeError, KeyError):
                pass
            return cast(None | SpaceApiKeyType0 | Unset, data)

        api_key = _parse_api_key(d.pop("apiKey", UNSET))

        def _parse_plan(data: object) -> None | SpacePlanType0 | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            try:
                if not isinstance(data, dict):
                    raise TypeError()
                plan_type_0 = SpacePlanType0.from_dict(data)

                return plan_type_0
            except (TypeError, ValueError, AttributeError, KeyError):
                pass
            return cast(None | SpacePlanType0 | Unset, data)

        plan = _parse_plan(d.pop("plan", UNSET))

        def _parse_pool(data: object) -> None | Pool | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            try:
                if not isinstance(data, dict):
                    raise TypeError()
                pool_type_1 = Pool.from_dict(data)

                return pool_type_1
            except (TypeError, ValueError, AttributeError, KeyError):
                pass
            return cast(None | Pool | Unset, data)

        pool = _parse_pool(d.pop("pool", UNSET))

        space = cls(
            created_at=created_at,
            cube=cube,
            id=id,
            name=name,
            product_mode=product_mode,
            tier=tier,
            api_key=api_key,
            plan=plan,
            pool=pool,
        )

        space.additional_properties = d
        return space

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
