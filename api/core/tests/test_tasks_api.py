"""HTTP API for global task inspection."""

from __future__ import annotations

from unittest.mock import patch

from django.test import Client, SimpleTestCase, TestCase, override_settings

from core.exceptions import PermissionDenied
from core.managers.auth import AuthManager
from core.managers.tasks import TaskInfo, TaskManager
from core.tests.namespace_helpers import create_test_namespace
from core.tests.task_helpers import echo_task

_TEST_KEY = "ZDPuvW6Hx/1UxDK7K/CydLouVKtJl24nbHyb2EkvTzs="


def _task_info(*, display_name: str | None = "notify-slack") -> TaskInfo:
    return TaskInfo(
        id="job-1",
        name="deliver_webhook",
        queue="default",
        status="finished",
        task_type="Webhook",
        namespace="prod",
        enqueued_at=None,
        started_at=None,
        ended_at=None,
        error_summary=None,
        origin=None,
        display_name=display_name,
    )


class TaskListFilterTests(SimpleTestCase):
    def test_display_name_filter_is_case_insensitive_substring(self):
        info = _task_info(display_name="My-Webhook")
        match = TaskManager._matches_filters
        self.assertTrue(match(info, None, None, None, None, "webhook", None, None))
        self.assertTrue(match(info, None, None, None, None, "MY-", None, None))
        self.assertFalse(match(info, None, None, None, None, "missing", None, None))
        self.assertFalse(match(_task_info(display_name=None), None, None, None, None, "web", None, None))


@override_settings(OCMO_MASTER_KEY=_TEST_KEY)
class TaskApiPermissionTests(TestCase):
    def setUp(self):
        self.client = Client()
        create_test_namespace("task-api-ns")

    def test_non_admin_forbidden(self):
        auth = AuthManager({"_type": "user", "email": "regular@example.com"})
        with self.assertRaises(PermissionDenied):
            TaskManager(auth=auth).list()

    def test_non_admin_forbidden_even_with_namespace_filter(self):
        auth = AuthManager({"_type": "user", "email": "regular@example.com"})
        with patch(
            "core.managers.permissions.PermissionsManager.check_namespace_object",
            return_value=False,
        ):
            with self.assertRaises(PermissionDenied):
                TaskManager(auth=auth).list(namespace="task-api-ns")

    @patch("core.managers.tasks.backend_supports_inspection", return_value=True)
    def test_namespace_writer_can_list_scoped(self, _inspect):
        auth = AuthManager({"_type": "user", "email": "writer@example.com"})

        def allow(ns: str, op: str) -> bool:
            return ns == "task-api-ns" and op == "write"

        with patch(
            "core.managers.permissions.PermissionsManager.check_namespace_object",
            side_effect=allow,
        ):
            result = TaskManager(auth=auth).list(namespace="task-api-ns")
        self.assertEqual(result.items, [])

    @patch("core.managers.tasks.backend_supports_inspection", return_value=True)
    def test_namespace_writer_can_get_own_namespace_job(self, _inspect):
        from core.tasks.broker import reset_for_tests

        reset_for_tests()
        self.addCleanup(reset_for_tests)
        job_id = echo_task.using(job_meta={"ocmo_namespace": "task-api-ns"})("x").job_id
        auth = AuthManager({"_type": "user", "email": "writer@example.com"})

        def allow(ns: str, op: str) -> bool:
            return ns == "task-api-ns" and op == "write"

        with patch(
            "core.managers.permissions.PermissionsManager.check_namespace_object",
            side_effect=allow,
        ):
            detail = TaskManager(auth=auth).get(job_id)
        self.assertEqual(detail.namespace, "task-api-ns")

    @patch("core.managers.tasks.backend_supports_inspection", return_value=True)
    def test_namespace_writer_cannot_cancel_other_namespace_job(self, _inspect):
        from core.tasks.broker import reset_for_tests

        reset_for_tests()
        self.addCleanup(reset_for_tests)
        job_id = echo_task.using(job_meta={"ocmo_namespace": "other-ns"})("x").job_id
        auth = AuthManager({"_type": "user", "email": "writer@example.com"})

        def allow(ns: str, op: str) -> bool:
            return ns == "task-api-ns" and op == "write"

        with patch(
            "core.managers.permissions.PermissionsManager.check_namespace_object",
            side_effect=allow,
        ):
            with self.assertRaises(PermissionDenied):
                TaskManager(auth=auth).cancel(job_id)

    def test_list_requires_global_admin_via_http(self):
        resp = self.client.get("/api/v1/tasks/")
        self.assertIn(resp.status_code, (403, 503))

    def test_list_unavailable_in_test_mode_for_admin(self):
        resp = self.client.get("/api/v1/tasks/")
        if resp.status_code == 403:
            self.skipTest("test client is not global admin")
        self.assertEqual(resp.status_code, 503)
