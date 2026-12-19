from __future__ import annotations

from collections.abc import Mapping
from typing import Any, Self, TypeVar

from attrs import define as _attrs_define
from attrs import field as _attrs_field

from ..models.billing_error_code import BillingErrorCode

T = TypeVar("T", bound="BillingError")


@_attrs_define
class BillingError:
    """A create, start, resize, pool or Cube-billing request that the space's billing state refuses. Match on `code`:
    pool_full (the pool has no room for the request; fields beside `code` name the short resource and what adding it
    costs), capacity_full (the fleet cannot take a pool this size), no_pool (a paid plan and no pool), no_plan (no paid
    plan, so nothing can be created, started or bought) stopped_limit (a customer-requested stop of a Sandbox Cube while
    the space already holds the most stopped Sandbox Cubes it may; `limit` and `current` sit beside `code`) and
    insufficient_funds (the first charge of a monthly Cube was refused because another charge on the space took the
    money after the balance check; nothing was created or charged, and priceUsd and shortfallUsd sit beside `code`).

        Example:
            {'error': 'This space has no Sandbox Pool. Buy a pool, or create the Cube with billing monthly.', 'code':
                'no_pool'}

        Attributes:
            error (str):
            code (BillingErrorCode):
    """

    error: str
    code: BillingErrorCode
    additional_properties: dict[str, Any] = _attrs_field(init=False, factory=dict)

    def to_dict(self) -> dict[str, Any]:
        error = self.error

        code = self.code.value

        field_dict: dict[str, Any] = {}
        field_dict.update(self.additional_properties)
        field_dict.update(
            {
                "error": error,
                "code": code,
            }
        )

        return field_dict

    @classmethod
    def from_dict(cls, src_dict: Mapping[str, Any]) -> Self:
        d = dict(src_dict)
        error = d.pop("error")

        code = BillingErrorCode(d.pop("code"))

        billing_error = cls(
            error=error,
            code=code,
        )

        billing_error.additional_properties = d
        return billing_error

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
