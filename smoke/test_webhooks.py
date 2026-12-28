"""Smoke tests for async webhook delivery (RQ worker + Valkey)."""

from __future__ import annotations

import json
import os
import uuid

import pytest
import requests

from ocmo_smoke.bootstrap import grant_smoke_permissions
from ocmo_smoke.client import OcmoApiClient
from ocmo_smoke.webhook_sink import WebhookSinkClient

_WEBHOOKS_YAML = """\
webhooks:
  - id: smoke-sink
    enabled: true
    url: {sink_url}
    events:
      - config.created
      - config.updated
    signature_key: "smoke-hmac-key"
    payload:
      preset: ocmo
"""


def _internal_sink_url() -> str:
    return os.environ.get(
        "OCMO_WEBHOOK_SINK_INTERNAL_URL",
        "http://webhook-sink:8080/hook",
    )


@pytest.fixture(scope="module")
def webhook_sink() -> WebhookSinkClient:
    sink = WebhookSinkClient()
    try:
        sink.clear()
    except requests.RequestException as exc:
        pytest.skip(f"webhook-sink not reachable at {sink.base_url}: {exc}")
    return sink


@pytest.fixture
def webhook_namespace(api_client: OcmoApiClient, webhook_sink: WebhookSinkClient) -> str:
    ns_name = f"smoke-webhook-{uuid.uuid4().hex[:8]}"
    created = api_client.create_namespace(ns_name)
    assert created.status_code in (200, 201), created.text
    grant_smoke_permissions(api_client, ns_name)

    sink_url = _internal_sink_url()
    webhooks_body = _WEBHOOKS_YAML.format(sink_url=sink_url)
    updated = api_client.update_config(ns_name, "_webhooks", webhooks_body)
    assert updated.ok, updated.text

    webhook_sink.clear()
    yield ns_name
    api_client.delete_namespace(ns_name)


@pytest.mark.smoke
@pytest.mark.webhooks
def test_config_create_triggers_webhook_delivery(
    api_client: OcmoApiClient,
    webhook_namespace: str,
    webhook_sink: WebhookSinkClient,
) -> None:
    config_path = "app/smoke-webhook"
    created = api_client.create_config(
        webhook_namespace, config_path, b"key: smoke\n"
    )
    assert created.status_code in (200, 201), created.text

    delivery = webhook_sink.wait_for_event("config.created", path=config_path)
    payload = json.loads(delivery["body"])
    assert payload["namespace"] == webhook_namespace
    assert payload["path"] == config_path
    headers_lower = {k.lower(): v for k, v in delivery["headers"].items()}
    assert "x-ocmo-signature" in headers_lower


@pytest.mark.smoke
@pytest.mark.webhooks
def test_config_update_triggers_webhook_delivery(
    api_client: OcmoApiClient,
    webhook_namespace: str,
    webhook_sink: WebhookSinkClient,
) -> None:
    config_path = "app/smoke-update"
    assert api_client.create_config(
        webhook_namespace, config_path, b"key: one\n"
    ).status_code in (200, 201)
    webhook_sink.wait_for_event("config.created", path=config_path)

    webhook_sink.clear()
    updated = api_client.update_config(webhook_namespace, config_path, "key: two\n")
    assert updated.ok, updated.text

    delivery = webhook_sink.wait_for_event("config.updated", path=config_path)
    payload = json.loads(delivery["body"])
    assert payload["event"] == "config.updated"
    assert payload["path"] == config_path