"""Task presentation helpers."""

from django.test import SimpleTestCase

import core.tasks  # noqa: F401 - register tasks
from core.tasks.presentation import (
    meta_config_path,
    meta_namespace,
    meta_task_type,
    meta_transformators,
    present_task_parameters,
    present_task_result,
    sandbox_logical_status,
    task_display_name,
)


class TaskPresentationTests(SimpleTestCase):
    def test_task_type_falls_back_to_spec(self):
        self.assertEqual(meta_task_type({}, "deliver_webhook"), "Webhook")
        self.assertEqual(meta_task_type({}, "gone"), "Task")

    def test_namespace_comes_from_meta_only(self):
        self.assertEqual(meta_namespace({"ocmo_namespace": "prod"}), "prod")
        self.assertIsNone(meta_namespace({}))
        self.assertEqual(meta_config_path({"ocmo_config_path": "app/cfg"}), "app/cfg")
        self.assertEqual(meta_transformators({"ocmo_transformators": ["a", "b"]}), ["a", "b"])

    def test_sandbox_logical_status(self):
        self.assertIsNone(sandbox_logical_status("failed", "run_in_sandbox", {"ok": False}))
        self.assertEqual(
            sandbox_logical_status("finished", "run_in_sandbox", {"ok": True}),
            ("finished", None),
        )
        status, err = sandbox_logical_status(
            "finished", "run_in_sandbox", {"ok": False, "error": "ValueError: x", "line": 3}
        )
        self.assertEqual((status, err), ("failed", "ValueError: x (line 3)"))

    def test_webhook_parameters_redacted(self):
        headers = {"X-OCMO-Signature": "abc", "Authorization": "Bearer t", "Content-Type": "application/json"}
        params = present_task_parameters(
            "deliver_webhook", ("w1", "http://example.com", b'{"a":1}', headers), {}, "prod"
        )
        self.assertEqual(params["headers"]["X-OCMO-Signature"], "(redacted)")
        self.assertEqual(params["headers"]["Authorization"], "(redacted)")
        self.assertEqual(params["body"], {"a": 1})
        self.assertEqual(params["namespace"], "prod")

    def test_task_display_name(self):
        from types import SimpleNamespace

        webhook = SimpleNamespace(
            func_name="deliver_webhook",
            meta={},
            args=("notify-hooks", "http://example.com", b"", {}),
        )
        self.assertEqual(task_display_name(webhook), "notify-hooks")

        sandbox = SimpleNamespace(
            func_name="run_in_sandbox",
            meta={"ocmo_transformators": ["upper", "tag"]},
            args=([], [], {}),
        )
        self.assertEqual(task_display_name(sandbox), "upper, tag")

        system = SimpleNamespace(
            func_name="tasks_housekeeping",
            meta={},
            args=(),
        )
        self.assertEqual(task_display_name(system), "tasks_housekeeping")

    def test_transformation_job_hides_script_data_and_result(self):
        args = ([["fix", "return secret_script"]], [{"password": "hunter2"}], {"namespace": "prod"})
        params = present_task_parameters("run_in_sandbox", args, {})
        self.assertEqual(params, {"transformators": ["fix"], "items": 1})
        summary = present_task_result(
            {"ok": True, "items": [{"password": "hunter2"}]},
            "run_in_sandbox",
        )
        self.assertEqual(
            summary,
            "A configuration object with 1 field was returned.",
        )
        self.assertNotIn("hunter2", summary)
        self.assertNotIn("ok", summary.lower())

        failed = present_task_result(
            {"ok": False, "error": "ValueError: x", "line": 3},
            "run_in_sandbox",
        )
        self.assertEqual(failed, "No data returned due to exception.")

        multi = present_task_result(
            {"ok": True, "items": [{"a": 1}, {"b": 2, "c": 3}]},
            "run_in_sandbox",
        )
        self.assertEqual(multi, "2 configuration objects were returned.")
