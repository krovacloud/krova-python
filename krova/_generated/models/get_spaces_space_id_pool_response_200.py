from __future__ import annotations

from collections.abc import Mapping
from typing import TYPE_CHECKING, Any, Self, TypeVar, cast

from attrs import define as _attrs_define

from ..models.get_spaces_space_id_pool_response_200_state import (
    GetSpacesSpaceIdPoolResponse200State,
)

if TYPE_CHECKING:
    from ..models.get_spaces_space_id_pool_response_200_pool_type_0 import (
        GetSpacesSpaceIdPoolResponse200PoolType0,
    )


T = TypeVar("T", bound="GetSpacesSpaceIdPoolResponse200")


@_attrs_define
class GetSpacesSpaceIdPoolResponse200:
    """
    Attributes:
        pool (GetSpacesSpaceIdPoolResponse200PoolType0 | None):
        state (GetSpacesSpaceIdPoolResponse200State):
    """

    pool: GetSpacesSpaceIdPoolResponse200PoolType0 | None
    state: GetSpacesSpaceIdPoolResponse200State

    def to_dict(self) -> dict[str, Any]:
        from ..models.get_spaces_space_id_pool_response_200_pool_type_0 import (
            GetSpacesSpaceIdPoolResponse200PoolType0,
        )

        pool: dict[str, Any] | None
        if isinstance(self.pool, GetSpacesSpaceIdPoolResponse200PoolType0):
            pool = self.pool.to_dict()
        else:
            pool = self.pool

        state = self.state.value

        field_dict: dict[str, Any] = {}

        field_dict.update(
            {
                "pool": pool,
                "state": state,
            }
        )

        return field_dict

    @classmethod
    def from_dict(cls, src_dict: Mapping[str, Any]) -> Self:
        from ..models.get_spaces_space_id_pool_response_200_pool_type_0 import (
            GetSpacesSpaceIdPoolResponse200PoolType0,
        )

        d = dict(src_dict)

        def _parse_pool(
            data: object,
        ) -> GetSpacesSpaceIdPoolResponse200PoolType0 | None:
            if data is None:
                return data
            try:
                if not isinstance(data, dict):
                    raise TypeError()
                pool_type_0 = GetSpacesSpaceIdPoolResponse200PoolType0.from_dict(data)

                return pool_type_0
            except (TypeError, ValueError, AttributeError, KeyError):
                pass
            return cast(GetSpacesSpaceIdPoolResponse200PoolType0 | None, data)

        pool = _parse_pool(d.pop("pool"))

        state = GetSpacesSpaceIdPoolResponse200State(d.pop("state"))

        get_spaces_space_id_pool_response_200 = cls(
            pool=pool,
            state=state,
        )

        return get_spaces_space_id_pool_response_200
