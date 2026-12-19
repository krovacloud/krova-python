from __future__ import annotations

from collections.abc import Mapping
from typing import TYPE_CHECKING, Any, Self, TypeVar, cast

from attrs import define as _attrs_define

from ..models.post_spaces_space_id_pool_preview_response_200_kind import (
    PostSpacesSpaceIdPoolPreviewResponse200Kind,
)

if TYPE_CHECKING:
    from ..models.post_spaces_space_id_pool_preview_response_200_effective import (
        PostSpacesSpaceIdPoolPreviewResponse200Effective,
    )
    from ..models.post_spaces_space_id_pool_preview_response_200_pending_change_type_0 import (
        PostSpacesSpaceIdPoolPreviewResponse200PendingChangeType0,
    )
    from ..models.post_spaces_space_id_pool_preview_response_200_target import (
        PostSpacesSpaceIdPoolPreviewResponse200Target,
    )


T = TypeVar("T", bound="PostSpacesSpaceIdPoolPreviewResponse200")


@_attrs_define
class PostSpacesSpaceIdPoolPreviewResponse200:
    """
    Attributes:
        kind (PostSpacesSpaceIdPoolPreviewResponse200Kind):
        target (PostSpacesSpaceIdPoolPreviewResponse200Target):
        effective (PostSpacesSpaceIdPoolPreviewResponse200Effective):
        pending_change (None | PostSpacesSpaceIdPoolPreviewResponse200PendingChangeType0):
        charge_now_usd (float):  Example: 13.
        full_difference_usd (float):  Example: 13.
        next_renewal_usd (float):  Example: 13.
        days_left (int | None):  Example: 12.
        period_end (None | str):  Example: 2026-02-15T00:00:00Z.
    """

    kind: PostSpacesSpaceIdPoolPreviewResponse200Kind
    target: PostSpacesSpaceIdPoolPreviewResponse200Target
    effective: PostSpacesSpaceIdPoolPreviewResponse200Effective
    pending_change: None | PostSpacesSpaceIdPoolPreviewResponse200PendingChangeType0
    charge_now_usd: float
    full_difference_usd: float
    next_renewal_usd: float
    days_left: int | None
    period_end: None | str

    def to_dict(self) -> dict[str, Any]:
        from ..models.post_spaces_space_id_pool_preview_response_200_pending_change_type_0 import (
            PostSpacesSpaceIdPoolPreviewResponse200PendingChangeType0,
        )

        kind = self.kind.value

        target = self.target.to_dict()

        effective = self.effective.to_dict()

        pending_change: dict[str, Any] | None
        if isinstance(
            self.pending_change,
            PostSpacesSpaceIdPoolPreviewResponse200PendingChangeType0,
        ):
            pending_change = self.pending_change.to_dict()
        else:
            pending_change = self.pending_change

        charge_now_usd = self.charge_now_usd

        full_difference_usd = self.full_difference_usd

        next_renewal_usd = self.next_renewal_usd

        days_left: int | None
        days_left = self.days_left

        period_end: None | str
        period_end = self.period_end

        field_dict: dict[str, Any] = {}

        field_dict.update(
            {
                "kind": kind,
                "target": target,
                "effective": effective,
                "pendingChange": pending_change,
                "chargeNowUsd": charge_now_usd,
                "fullDifferenceUsd": full_difference_usd,
                "nextRenewalUsd": next_renewal_usd,
                "daysLeft": days_left,
                "periodEnd": period_end,
            }
        )

        return field_dict

    @classmethod
    def from_dict(cls, src_dict: Mapping[str, Any]) -> Self:
        from ..models.post_spaces_space_id_pool_preview_response_200_effective import (
            PostSpacesSpaceIdPoolPreviewResponse200Effective,
        )
        from ..models.post_spaces_space_id_pool_preview_response_200_pending_change_type_0 import (
            PostSpacesSpaceIdPoolPreviewResponse200PendingChangeType0,
        )
        from ..models.post_spaces_space_id_pool_preview_response_200_target import (
            PostSpacesSpaceIdPoolPreviewResponse200Target,
        )

        d = dict(src_dict)
        kind = PostSpacesSpaceIdPoolPreviewResponse200Kind(d.pop("kind"))

        target = PostSpacesSpaceIdPoolPreviewResponse200Target.from_dict(
            d.pop("target")
        )

        effective = PostSpacesSpaceIdPoolPreviewResponse200Effective.from_dict(
            d.pop("effective")
        )

        def _parse_pending_change(
            data: object,
        ) -> None | PostSpacesSpaceIdPoolPreviewResponse200PendingChangeType0:
            if data is None:
                return data
            try:
                if not isinstance(data, dict):
                    raise TypeError()
                pending_change_type_0 = (
                    PostSpacesSpaceIdPoolPreviewResponse200PendingChangeType0.from_dict(
                        data
                    )
                )

                return pending_change_type_0
            except (TypeError, ValueError, AttributeError, KeyError):
                pass
            return cast(
                None | PostSpacesSpaceIdPoolPreviewResponse200PendingChangeType0, data
            )

        pending_change = _parse_pending_change(d.pop("pendingChange"))

        charge_now_usd = d.pop("chargeNowUsd")

        full_difference_usd = d.pop("fullDifferenceUsd")

        next_renewal_usd = d.pop("nextRenewalUsd")

        def _parse_days_left(data: object) -> int | None:
            if data is None:
                return data
            return cast(int | None, data)

        days_left = _parse_days_left(d.pop("daysLeft"))

        def _parse_period_end(data: object) -> None | str:
            if data is None:
                return data
            return cast(None | str, data)

        period_end = _parse_period_end(d.pop("periodEnd"))

        post_spaces_space_id_pool_preview_response_200 = cls(
            kind=kind,
            target=target,
            effective=effective,
            pending_change=pending_change,
            charge_now_usd=charge_now_usd,
            full_difference_usd=full_difference_usd,
            next_renewal_usd=next_renewal_usd,
            days_left=days_left,
            period_end=period_end,
        )

        return post_spaces_space_id_pool_preview_response_200
