"""krova.models re-exports the generated models the SDK's calls return."""

from __future__ import annotations

import pytest
from test_cubes import json_response, make_client, pagination_json
from test_webhooks import webhook_json

import krova.models as models


def test_every_exported_name_is_a_class():
    for name in models.__all__:
        assert isinstance(getattr(models, name), type), name


def test_the_models_are_what_the_calls_return():
    client, _ = make_client(
        json_response(
            200, {"webhooks": [webhook_json()], "pagination": pagination_json(1)}
        )
    )

    assert isinstance(client.webhooks.list()[0], models.Webhook)


@pytest.mark.parametrize(
    "name",
    [
        "Backup",
        "BackupShare",
        "Domain",
        "Image",
        "Region",
        "Snapshot",
        "Space",
        "TcpMapping",
        "Webhook",
        "WebhookDelivery",
    ],
)
def test_the_resource_models_are_exported(name: str):
    assert name in models.__all__
