"""The Sandbox Pool: read it, buy or resize it, the fixed sizes, a price preview and the usage."""

from __future__ import annotations

from ._generated.api.pool import get_spaces_space_id_pool as _get_pool
from ._generated.api.pool import get_spaces_space_id_pool_menu as _get_menu
from ._generated.api.pool import get_spaces_space_id_pool_usage as _get_usage
from ._generated.api.pool import post_spaces_space_id_pool_preview as _preview
from ._generated.api.pool import put_spaces_space_id_pool as _set_pool
from ._generated.models.get_spaces_space_id_pool_menu_response_200 import (
    GetSpacesSpaceIdPoolMenuResponse200,
)
from ._generated.models.get_spaces_space_id_pool_response_200 import (
    GetSpacesSpaceIdPoolResponse200,
)
from ._generated.models.get_spaces_space_id_pool_usage_response_200 import (
    GetSpacesSpaceIdPoolUsageResponse200,
)
from ._generated.models.post_spaces_space_id_pool_preview_body import (
    PostSpacesSpaceIdPoolPreviewBody,
)
from ._generated.models.post_spaces_space_id_pool_preview_response_200 import (
    PostSpacesSpaceIdPoolPreviewResponse200,
)
from ._generated.models.put_spaces_space_id_pool_body import PutSpacesSpaceIdPoolBody
from ._generated.models.put_spaces_space_id_pool_response_200 import (
    PutSpacesSpaceIdPoolResponse200,
)
from ._generated.types import UNSET
from ._http import Transport


class SandboxPool:
    """``client.pool``: the Space's Sandbox Pool.

    A Sandbox Pool is the vCPU, RAM and disk that a Space's Sandbox Cubes (``billing="pool"``)
    share. It is bought monthly by vCPU and GB of disk, both whole numbers, and RAM follows at
    exactly 2 GB per vCPU. A plan never includes a pool, and a Space needs a paid plan to buy one.
    Reading needs ``billing.view``, changing the pool needs ``billing.manage``, and an API key
    limited to one Cube is refused with ``ForbiddenCubeScopedKeyError``. A deployment where the
    pools are not switched on (a local or test server) answers 404 with code
    ``pool_not_available``. Prices are in US dollars.
    """

    def __init__(self, transport: Transport, space_id: str) -> None:
        self._transport = transport
        self._space_id = space_id

    def get(self) -> GetSpacesSpaceIdPoolResponse200:
        """The Space's billing ``state`` (``exempt``, ``no_plan``, ``no_pool`` or ``active``) and
        its ``pool``: the size, the monthly price, the period it renews in and any change
        scheduled for the end of the period. ``pool`` is ``None`` when the Space has none."""
        response = self._transport.call(_get_pool, self._space_id)
        return GetSpacesSpaceIdPoolResponse200.from_dict(response.json())

    def set(
        self,
        *,
        vcpu: int,
        disk_gb: int,
        request_id: str | None = None,
        idempotency_key: str | None = None,
    ) -> PutSpacesSpaceIdPoolResponse200:
        """Buy the first pool, or resize it, to ``vcpu`` and ``disk_gb`` (whole numbers).

        The bounds are in ``client.pool.menu().bounds`` and ``client.catalog.pricing().pool``. The
        first purchase starts the pool's one anniversary and is charged in full. An increase is
        charged at once for the difference, prorated to the day, and takes effect immediately. A
        decrease takes effect at the end of the period and is refused while the Space uses more
        than the new size. ``vcpu=0, disk_gb=0`` cancels the pool at the end of the period and
        deletes nothing. The charge draws on plan credit, then the balance, then the saved card.

        The result's ``status`` is ``purchased`` or ``increased`` (charged now; ``charged_usd`` and
        the part each source paid are set), ``scheduled`` (a decrease or cancel for the end of the
        period; ``kind`` and ``effective_at`` are set) or ``unchanged``. Price it first with
        ``preview``. ``request_id`` (8 to 64 characters) makes an increase idempotent: the same id
        never charges twice. An ``idempotency_key`` makes a retried call return the first answer.

        Refusals: 402 (``no_card``, ``card_declined`` or ``requires_action``, the shortfall could
        not be charged and nothing changed), 409 (``pool_in_use``, ``capacity_full``,
        ``no_plan``, ``already_processing``, ``changed_during_charge`` or ``period_ended``) and 422
        (``invalid_size``). Match on ``error.code``.
        """
        body = PutSpacesSpaceIdPoolBody(
            vcpu=vcpu,
            disk_gb=disk_gb,
            request_id=UNSET if request_id is None else request_id,
        )
        response = self._transport.call(
            _set_pool,
            self._space_id,
            body=body,
            idempotency_key=UNSET if idempotency_key is None else idempotency_key,
        )
        return PutSpacesSpaceIdPoolResponse200.from_dict(response.json())

    def menu(self) -> GetSpacesSpaceIdPoolMenuResponse200:
        """The fixed pool sizes offered as a shortcut, each with its monthly price and the largest
        Sandbox Cube it allows (``menu``), and the bounds a custom size must stay within
        (``bounds``). A custom size costs the same per resource."""
        response = self._transport.call(_get_menu, self._space_id)
        return GetSpacesSpaceIdPoolMenuResponse200.from_dict(response.json())

    def preview(self, *, vcpu: int, disk_gb: int) -> PostSpacesSpaceIdPoolPreviewResponse200:
        """Price a pool size and change nothing: the ``kind`` of change, the monthly price of the
        size, what it charges now (``charge_now_usd``, prorated to the day for an increase), what
        applies at the end of the period and what the next renewal charges. A decrease the Space's
        usage would block raises the same 409 as ``set``."""
        body = PostSpacesSpaceIdPoolPreviewBody(vcpu=vcpu, disk_gb=disk_gb)
        response = self._transport.call(_preview, self._space_id, body=body)
        return PostSpacesSpaceIdPoolPreviewResponse200.from_dict(response.json())

    def usage(self) -> GetSpacesSpaceIdPoolUsageResponse200:
        """What the Space's Sandbox Cubes use of the pool: vCPU, RAM and disk against what was
        bought (kept backups count against the disk), the running and alive Cube counts, the
        stopped or paused Cubes against the limit a stop you ask for is refused at, and the
        largest single Sandbox Cube the pool allows."""
        response = self._transport.call(_get_usage, self._space_id)
        return GetSpacesSpaceIdPoolUsageResponse200.from_dict(response.json())
