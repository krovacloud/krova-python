from __future__ import annotations

from collections.abc import Mapping
from typing import TYPE_CHECKING, Any, Self, TypeVar, cast

from attrs import define as _attrs_define

from ..models.put_spaces_space_id_pool_response_200_kind import (
    PutSpacesSpaceIdPoolResponse200Kind,
)
from ..models.put_spaces_space_id_pool_response_200_status import (
    PutSpacesSpaceIdPoolResponse200Status,
)
from ..types import UNSET, Unset

if TYPE_CHECKING:
    from ..models.put_spaces_space_id_pool_response_200_pool_type_0 import (
        PutSpacesSpaceIdPoolResponse200PoolType0,
    )


T = TypeVar("T", bound="PutSpacesSpaceIdPoolResponse200")


@_attrs_define
class PutSpacesSpaceIdPoolResponse200:
    """
    Attributes:
        pool (None | PutSpacesSpaceIdPoolResponse200PoolType0):
        status (PutSpacesSpaceIdPoolResponse200Status):
        charged_usd (float | Unset):  Example: 13.
        effective_at (str | Unset):  Example: 2026-02-15T00:00:00Z.
        from_card_usd (float | Unset):
        from_plan_credit_usd (float | Unset):  Example: 13.
        from_wallet_usd (float | Unset):
        kind (PutSpacesSpaceIdPoolResponse200Kind | Unset):
    """

    pool: None | PutSpacesSpaceIdPoolResponse200PoolType0
    status: PutSpacesSpaceIdPoolResponse200Status
    charged_usd: float | Unset = UNSET
    effective_at: str | Unset = UNSET
    from_card_usd: float | Unset = UNSET
    from_plan_credit_usd: float | Unset = UNSET
    from_wallet_usd: float | Unset = UNSET
    kind: PutSpacesSpaceIdPoolResponse200Kind | Unset = UNSET

    def to_dict(self) -> dict[str, Any]:
        from ..models.put_spaces_space_id_pool_response_200_pool_type_0 import (
            PutSpacesSpaceIdPoolResponse200PoolType0,
        )

        pool: dict[str, Any] | None
        if isinstance(self.pool, PutSpacesSpaceIdPoolResponse200PoolType0):
            pool = self.pool.to_dict()
        else:
            pool = self.pool

        status = self.status.value

        charged_usd = self.charged_usd

        effective_at = self.effective_at

        from_card_usd = self.from_card_usd

        from_plan_credit_usd = self.from_plan_credit_usd

        from_wallet_usd = self.from_wallet_usd

        kind: str | Unset = UNSET
        if not isinstance(self.kind, Unset):
            kind = self.kind.value

        field_dict: dict[str, Any] = {}

        field_dict.update(
            {
                "pool": pool,
                "status": status,
            }
        )
        if charged_usd is not UNSET:
            field_dict["chargedUsd"] = charged_usd
        if effective_at is not UNSET:
            field_dict["effectiveAt"] = effective_at
        if from_card_usd is not UNSET:
            field_dict["fromCardUsd"] = from_card_usd
        if from_plan_credit_usd is not UNSET:
            field_dict["fromPlanCreditUsd"] = from_plan_credit_usd
        if from_wallet_usd is not UNSET:
            field_dict["fromWalletUsd"] = from_wallet_usd
        if kind is not UNSET:
            field_dict["kind"] = kind

        return field_dict

    @classmethod
    def from_dict(cls, src_dict: Mapping[str, Any]) -> Self:
        from ..models.put_spaces_space_id_pool_response_200_pool_type_0 import (
            PutSpacesSpaceIdPoolResponse200PoolType0,
        )

        d = dict(src_dict)

        def _parse_pool(
            data: object,
        ) -> None | PutSpacesSpaceIdPoolResponse200PoolType0:
            if data is None:
                return data
            try:
                if not isinstance(data, dict):
                    raise TypeError()
                pool_type_0 = PutSpacesSpaceIdPoolResponse200PoolType0.from_dict(data)

                return pool_type_0
            except (TypeError, ValueError, AttributeError, KeyError):
                pass
            return cast(None | PutSpacesSpaceIdPoolResponse200PoolType0, data)

        pool = _parse_pool(d.pop("pool"))

        status = PutSpacesSpaceIdPoolResponse200Status(d.pop("status"))

        charged_usd = d.pop("chargedUsd", UNSET)

        effective_at = d.pop("effectiveAt", UNSET)

        from_card_usd = d.pop("fromCardUsd", UNSET)

        from_plan_credit_usd = d.pop("fromPlanCreditUsd", UNSET)

        from_wallet_usd = d.pop("fromWalletUsd", UNSET)

        _kind = d.pop("kind", UNSET)
        kind: PutSpacesSpaceIdPoolResponse200Kind | Unset
        if isinstance(_kind, Unset):
            kind = UNSET
        else:
            kind = PutSpacesSpaceIdPoolResponse200Kind(_kind)

        put_spaces_space_id_pool_response_200 = cls(
            pool=pool,
            status=status,
            charged_usd=charged_usd,
            effective_at=effective_at,
            from_card_usd=from_card_usd,
            from_plan_credit_usd=from_plan_credit_usd,
            from_wallet_usd=from_wallet_usd,
            kind=kind,
        )

        return put_spaces_space_id_pool_response_200
