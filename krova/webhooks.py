"""Webhook endpoints: list, get, create, delete and recent deliveries.

The API describes none of the webhook responses in the spec yet, so these are read from the JSON
the handlers send: ``webhooks``, ``webhook`` and ``deliveries``.
"""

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
from ._generated.models.post_spaces_space_id_webhooks_body import PostSpacesSpaceIdWebhooksBody
from ._generated.models.post_spaces_space_id_webhooks_body_events_item import (
    PostSpacesSpaceIdWebhooksBodyEventsItem,
)
from ._generated.models.webhook import Webhook
from ._generated.models.webhook_delivery import WebhookDelivery
from ._generated.types import UNSET
from ._http import Transport


@dataclass(frozen=True)
class WebhookWithSecret:
    """A new endpoint and its signing secret.

    The secret is shown once, in the create response. Store it then: it is not returned again.
    """

    webhook: Webhook
    secret: str = field(repr=False)  # kept out of repr, so a log line or traceback cannot leak it


class Webhooks:
    """``client.webhooks``: where Krova sends event notifications for a Space."""

    def __init__(self, transport: Transport, space_id: str) -> None:
        self._transport = transport
        self._space_id = space_id

    def list(self) -> list[Webhook]:
        """List the Space's endpoints. The list omits each endpoint's ``description``."""
        response = self._transport.call(_list_webhooks, self._space_id)
        return [Webhook.from_dict(w) for w in response.json()["webhooks"]]

    def get(self, endpoint_id: str) -> Webhook:
        """Get one endpoint, with its ``description``."""
        response = self._transport.call(_get_webhook, self._space_id, endpoint_id)
        return Webhook.from_dict(response.json()["webhook"])

    def create(
        self,
        *,
        url: str,
        events: Sequence[str],
        description: str | None = None,
    ) -> WebhookWithSecret:
        """Add an endpoint for the given event names, for example ``"cube.running"``.

        ``events`` must be a non-empty list of names the API knows; an unknown one raises
        ``ValueError`` before anything is sent. The URL must be reachable on the public internet:
        the API refuses addresses it considers unsafe with 400. ``description`` is an optional
        label.
        """
        body = PostSpacesSpaceIdWebhooksBody(
            url=url,
            events=[PostSpacesSpaceIdWebhooksBodyEventsItem(e) for e in events],
            description=UNSET if description is None else description,
        )
        response = self._transport.call(_create_webhook, self._space_id, body=body)
        data = dict(response.json()["webhook"])
        secret = data.pop("secret")  # not part of the Webhook model: it lives only on the result
        return WebhookWithSecret(webhook=Webhook.from_dict(data), secret=secret)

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
        return [WebhookDelivery.from_dict(d) for d in response.json()["deliveries"]]
