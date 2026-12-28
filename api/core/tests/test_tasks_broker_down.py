"""Committed writes must succeed when the task broker is unreachable."""

from __future__ import annotations

from unittest.mock import MagicMock, patch

from django.test import Client, TransactionTestCase, override_settings
from redis.exceptions import ConnectionError as RedisConnectionError

from core.managers.tree import TreeManager
from core.managers.webhook import WebhookManager
from core.tests.test_webhooks import (
    _PROPAGATION_RULES,
    _TEST_MASTER_KEY,
    _WEBHOOKS_CFG,
    _create_full_test_namespace,
)


# TransactionTestCase: on_commit must fire where it does in production, not at the end of the test.
@override_settings(OCMO_MASTER_KEY=_TEST_MASTER_KEY)
class BrokerDownTests(TransactionTestCase):
    def setUp(self):
        http = patch("requests.post", return_value=MagicMock(ok=True, status_code=200))
        http.start()
        self.addCleanup(http.stop)
        WebhookManager._config_cache.clear()
        self.client = Client()
        self.ns = _create_full_test_namespace("broker-down")
        self.ns.change_requests_enabled = True
        self.ns.change_requests_required_approvals = 0
        self.ns.save()
        TreeManager(self.ns, "_webhooks", auth=None).update_item(_WEBHOOKS_CFG)
        self.ns.refresh_from_db()
        WebhookManager._config_cache.clear()
        self.base = f"/api/v1/ns/{self.ns.name}"

    def tearDown(self):
        WebhookManager._config_cache.clear()

    def _create(self, path: str, body: str) -> None:
        resp = self.client.post(f"{self.base}/~config/~create/{path}", data=body, content_type="application/yaml")
        self.assertEqual(resp.status_code, 201, resp.content)

    def _broker_down(self):
        error = RedisConnectionError("secret-broker-detail")
        return patch("core.tasks.registry.get_queue", side_effect=error)

    def test_propagation_reports_updated_targets(self):
        self._create("proj/source", _PROPAGATION_RULES)
        self._create("proj/target", "mode: data\nkey: target\n")
        with self._broker_down(), self.assertLogs("core.tasks.registry", "ERROR") as logs:
            resp = self.client.post(f"{self.base}/~propagate/proj/source")
        self.assertEqual(resp.status_code, 200, resp.content)
        self.assertEqual([t["status"] for t in resp.json()["targets"]], ["updated"])
        output = "\n".join(logs.output)
        self.assertIn("deliver_webhook", output)
        self.assertNotIn("secret-broker-detail", output)
        self.assertNotIn("hooks.example.com", output)

    def test_change_request_apply_succeeds(self):
        self._create("app/cfg", "key: v1\n")
        created = self.client.post(
            f"{self.base}/~change-requests/app/cfg?title=t", data="key: v2\n", content_type="text/plain"
        )
        self.assertEqual(created.status_code, 201, created.content)
        with self._broker_down(), self.assertLogs("core.tasks.registry", "ERROR"):
            resp = self.client.post(f"{self.base}/~change-requests/app/cfg/~apply/?number=1")
        self.assertEqual(resp.status_code, 200, resp.content)
        self.assertEqual(resp.json()["status"], "applied")
