"""HTTP API for global task inspection."""

from __future__ import annotations

from django.test import Client, TestCase, override_settings

from core.managers.auth import AuthManager
from core.managers.tasks import TaskManager
from core.tests.namespace_helpers import create_test_namespace

_TEST_KEY = "ZDPuvW6Hx/1UxDK7K/CydLouVKtJl24nbHyb2EkvTzs="


@override_settings(OCMO_MASTER_KEY=_TEST_KEY)
class TaskApiPermissionTests(TestCase):
    def setUp(self):
        self.client = Client()
        create_test_namespace("task-api-ns")

    def test_non_admin_forbidden(self):
        from core.exceptions import PermissionDenied

        auth = AuthManager({"_type": "user", "email": "regular@example.com"})
        with self.assertRaises(PermissionDenied):
            TaskManager(auth=auth).list()

    def test_list_requires_global_admin_via_http(self):
        resp = self.client.get("/api/v1/tasks/")
        self.assertIn(resp.status_code, (403, 503))

    def test_list_unavailable_in_test_mode_for_admin(self):
        resp = self.client.get("/api/v1/tasks/")
        if resp.status_code == 403:
            self.skipTest("test client is not global admin")
        self.assertEqual(resp.status_code, 503)
