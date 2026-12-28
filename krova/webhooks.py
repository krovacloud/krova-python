"""Webhook endpoints: list, get, create, delete and recent deliveries."""

from __future__ import annotations

from collections.abc import Sequence
from dataclasses import dataclass, field

from ._generated.api.webhooks import (
    delete_spaces_space_id_webhooks_endpoint_id as _delete_webhook,
)
from ._generated.api.webhooks import (
    get_spaces_space_id_webhooks as _list_webhooks,
)
from ._generated.api.webhooks import (
    get_spaces_space_id_webhooks_endpoint_id as _get_webhook,
)
from ._generated.api.webhooks import (
    get_spaces_space_id_webhooks_endpoint_id_deliveries as _list_deliveries,
)
from ._generated.api.webhooks import (
    post_spaces_space_id_webhooks as _create_webhook,
)
from ._generated.models.get_spaces_space_id_webhooks_endpoint_id_deliveries_response_200 import (
    GetSpacesSpaceIdWebhooksEndpointIdDeliveriesResponse200,
)
from ._generated.models.get_spaces_space_id_webhooks_endpoint_id_response_200 import (
    GetSpacesSpaceIdWebhooksEndpointIdResponse200,
)
from ._generated.models.get_spaces_space_id_webhooks_response_200 import (
    GetSpacesSpaceIdWebhooksResponse200,
)
from ._generated.models.post_spaces_space_id_webhooks_body import PostSpacesSpaceIdWebhooksBody
from ._generated.models.post_spaces_space_id_webhooks_body_events_item import (
    PostSpacesSpaceIdWebhooksBodyEventsItem,
)
from ._generated.models.post_spaces_space_id_webhooks_response_201 import (
    PostSpacesSpaceIdWebhooksResponse201,
)
from ._generated.models.webhook import Webhook
from ._generated.models.webhook_delivery import WebhookDelivery
from ._generated.types import UNSET
from ._http import Transport, complete_page
from .webhook_events import WebhookEvent

# The most items the API returns per page.
_MAX_PAGE_SIZE = 100


@dataclass(frozen=True)
class WebhookPage:
    """One page of ``Webhooks.list_page``: the endpoints on it and where they sit in the list."""

    webhooks: list[Webhook]
    page: int
    limit: int
    total: int
    total_pages: int


@dataclass(frozen=True)
class WebhookCreated:
    """A new endpoint and its signing secret.

    The secret is shown once, in the create response. Store it then: it is not returned again.
    It is left out of ``repr``, so printing or logging this object does not leak it.
    """

    webhook: Webhook
    secret: str = field(repr=False)  # kept out of repr, so a log line or traceback cannot leak it


class Webhooks:
    """``client.webhooks``: where Krova sends event notifications for a Space."""

    def __init__(self, transport: Transport, space_id: str) -> None:
        self._transport = transport
        self._space_id = space_id

    def list_page(
        self, *, page: int | None = None, limit: int | None = None
    ) -> WebhookPage:
        """Fetch one page of the Space's endpoints, with their place in the whole list.

        Leave ``page`` and ``limit`` out to take the API's defaults (page 1, 10 per page); the
        API clamps ``limit`` to 1 to 100. The list omits each endpoint's ``description``. For
        every endpoint, call ``list`` instead.
        """
        response = self._transport.call(
            _list_webhooks,
            self._space_id,
            page=UNSET if page is None else page,
            limit=UNSET if limit is None else limit,
        )
        data = response.json()
        if "pagination" not in data:
            data["pagination"] = complete_page(data["webhooks"])
        parsed = GetSpacesSpaceIdWebhooksResponse200.from_dict(data)
        return WebhookPage(
            webhooks=parsed.webhooks,
            page=parsed.pagination.page,
            limit=parsed.pagination.limit,
            total=parsed.pagination.total,
            total_pages=parsed.pagination.total_pages,
        )

    def list(self) -> list[Webhook]:
        """List every endpoint in the Space. The list omits each endpoint's ``description``.

        The API returns 10 endpoints per page unless asked for more, so this reads each page at
        100 until the last one. The pages are read one after another, so an endpoint added or
        removed while the walk runs shifts the later ones: one that moves down a page is seen
        twice and returned once, and one that moves up a page can be missed. Call ``list`` again
        if endpoints are changing while you read them.
        """
        webhooks: dict[str, Webhook] = {}
        page = 1
        while True:
            result = self.list_page(page=page, limit=_MAX_PAGE_SIZE)
            for webhook in result.webhooks:
                webhooks.setdefault(webhook.id, webhook)
            if page >= result.total_pages:
                return list(webhooks.values())
            page += 1

    def get(self, endpoint_id: str) -> Webhook:
        """Get one endpoint, with its ``description``."""
        response = self._transport.call(_get_webhook, self._space_id, endpoint_id)
        return GetSpacesSpaceIdWebhooksEndpointIdResponse200.from_dict(response.json()).webhook

    def create(
        self,
        *,
        url: str,
        events: Sequence[WebhookEvent | str],
        description: str | None = None,
    ) -> WebhookCreated:
        """Add an endpoint for the given event names, for example ``"cube.running"``.

        ``events`` must be a non-empty list of names the API knows, and ``WebhookEvent`` lists them
        so a type checker can offer them. An unknown one raises ``ValueError`` before anything is
        sent. The URL must be reachable on the public internet: the API refuses addresses it
        considers unsafe with 400. ``description`` is an optional label.
        """
        body = PostSpacesSpaceIdWebhooksBody(
            url=url,
            events=[PostSpacesSpaceIdWebhooksBodyEventsItem(e) for e in events],
            description=UNSET if description is None else description,
        )
        response = self._transport.call(_create_webhook, self._space_id, body=body)
        # The generated model of the answer carries the secret in its own repr, so it is split
        # off: the Webhook has none, and the secret lives only on the result, hidden from repr.
        created = PostSpacesSpaceIdWebhooksResponse201.from_dict(response.json()).webhook
        webhook = Webhook(
            id=created.id,
            url=created.url,
            events=created.events,
            enabled=created.enabled,
            created_at=created.created_at,
            updated_at=created.updated_at,
            description=created.description,
        )
        return WebhookCreated(webhook=webhook, secret=created.secret)

    def delete(self, endpoint_id: str) -> None:
        """Delete an endpoint."""
        self._transport.call(_delete_webhook, self._space_id, endpoint_id)

    def deliveries(self, endpoint_id: str, *, limit: int | None = None) -> list[WebhookDelivery]:
        """Recent deliveries to an endpoint, newest first. ``limit`` is at most 100 (default 50)."""
        response = self._transport.call(
            _list_deliveries,
            self._space_id,
            endpoint_id,
            limit=UNSET if limit is None else limit,
        )
        return GetSpacesSpaceIdWebhooksEndpointIdDeliveriesResponse200.from_dict(
            response.json()
        ).deliveries
