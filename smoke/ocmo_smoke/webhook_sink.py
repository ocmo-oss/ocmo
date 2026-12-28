"""HTTP client for the dev-compose webhook-sink service."""

from __future__ import annotations

import json
import os
import time
from typing import Any
import requests


class WebhookSinkClient:
    def __init__(self, base_url: str | None = None, timeout: float = 5.0):
        self.base_url = (
            base_url or os.environ.get("OCMO_WEBHOOK_SINK_URL", "http://localhost:9191")
        ).rstrip("/")
        self.timeout = timeout

    def clear(self) -> None:
        resp = requests.get(f"{self.base_url}/clear", timeout=self.timeout)
        resp.raise_for_status()

    def deliveries(self) -> list[dict[str, Any]]:
        resp = requests.get(f"{self.base_url}/deliveries", timeout=self.timeout)
        resp.raise_for_status()
        data = resp.json()
        return data if isinstance(data, list) else []

    def wait_for_event(
        self,
        event: str,
        *,
        path: str | None = None,
        timeout: float = 45.0,
        poll_interval: float = 0.5,
    ) -> dict[str, Any]:
        deadline = time.monotonic() + timeout
        while time.monotonic() < deadline:
            for delivery in reversed(self.deliveries()):
                try:
                    body = json.loads(delivery.get("body") or "{}")
                except json.JSONDecodeError:
                    continue
                if body.get("event") != event:
                    continue
                if path is not None and body.get("path") != path:
                    continue
                return delivery
            time.sleep(poll_interval)
        raise TimeoutError(
            f"Webhook event {event!r} path={path!r} not received within {timeout}s"
        )