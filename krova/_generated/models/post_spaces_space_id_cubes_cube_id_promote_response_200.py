from __future__ import annotations

import datetime
from collections.abc import Mapping
from typing import Any, Self, TypeVar

from attrs import define as _attrs_define
from attrs import field as _attrs_field
from dateutil.parser import isoparse

from ..models.post_spaces_space_id_cubes_cube_id_promote_response_200_billing import (
    PostSpacesSpaceIdCubesCubeIdPromoteResponse200Billing,
)

T = TypeVar("T", bound="PostSpacesSpaceIdCubesCubeIdPromoteResponse200")


@_attrs_define
class PostSpacesSpaceIdCubesCubeIdPromoteResponse200:
    """
    Example:
        {'billing': 'monthly', 'cubeId': 'p3k8w1x7ma9s2dhq4vnz6tbe', 'cycleEndsAt': '2026-02-15T00:00:00Z',
            'cycleStartedAt': '2026-01-15T00:00:00Z', 'monthlyPriceUsd': '12.0000'}

    Attributes:
        billing (PostSpacesSpaceIdCubesCubeIdPromoteResponse200Billing):
        cube_id (str):
        cycle_ends_at (datetime.datetime): When the paid month ends and the next charge is taken.
        cycle_started_at (datetime.datetime):
        monthly_price_usd (str): The flat monthly price in US dollars as a decimal string, e.g. `12.0000`.
    """

    billing: PostSpacesSpaceIdCubesCubeIdPromoteResponse200Billing
    cube_id: str
    cycle_ends_at: datetime.datetime
    cycle_started_at: datetime.datetime
    monthly_price_usd: str
    additional_properties: dict[str, Any] = _attrs_field(init=False, factory=dict)

    def to_dict(self) -> dict[str, Any]:
        billing = self.billing.value

        cube_id = self.cube_id

        cycle_ends_at = self.cycle_ends_at.isoformat()

        cycle_started_at = self.cycle_started_at.isoformat()

        monthly_price_usd = self.monthly_price_usd

        field_dict: dict[str, Any] = {}
        field_dict.update(self.additional_properties)
        field_dict.update(
            {
                "billing": billing,
                "cubeId": cube_id,
                "cycleEndsAt": cycle_ends_at,
                "cycleStartedAt": cycle_started_at,
                "monthlyPriceUsd": monthly_price_usd,
            }
        )

        return field_dict

    @classmethod
    def from_dict(cls, src_dict: Mapping[str, Any]) -> Self:
        d = dict(src_dict)
        billing = PostSpacesSpaceIdCubesCubeIdPromoteResponse200Billing(
            d.pop("billing")
        )

        cube_id = d.pop("cubeId")

        cycle_ends_at = isoparse(d.pop("cycleEndsAt"))

        cycle_started_at = isoparse(d.pop("cycleStartedAt"))

        monthly_price_usd = d.pop("monthlyPriceUsd")

        post_spaces_space_id_cubes_cube_id_promote_response_200 = cls(
            billing=billing,
            cube_id=cube_id,
            cycle_ends_at=cycle_ends_at,
            cycle_started_at=cycle_started_at,
            monthly_price_usd=monthly_price_usd,
        )

        post_spaces_space_id_cubes_cube_id_promote_response_200.additional_properties = d
        return post_spaces_space_id_cubes_cube_id_promote_response_200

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
