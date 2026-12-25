"""Task presentation helpers."""

from django.test import SimpleTestCase

import core.tasks  # noqa: F401 - register tasks
from core.tasks.presentation import meta_namespace, meta_task_type, present_task_parameters


class TaskPresentationTests(SimpleTestCase):
    def test_task_type_falls_back_to_spec(self):
        self.assertEqual(meta_task_type({}, "deliver_webhook"), "Webhook")
        self.assertEqual(meta_task_type({}, "gone"), "Task")

    def test_namespace_comes_from_meta_only(self):
        self.assertEqual(meta_namespace({"ocmo_namespace": "prod"}), "prod")
        self.assertIsNone(meta_namespace({}))

    def test_webhook_parameters_redacted(self):
        headers = {"X-OCMO-Signature": "abc", "Authorization": "Bearer t", "Content-Type": "application/json"}
        params = present_task_parameters(
            "deliver_webhook", ("w1", "http://example.com", b'{"a":1}', headers), {}, "prod"
        )
        self.assertEqual(params["headers"]["X-OCMO-Signature"], "(redacted)")
        self.assertEqual(params["headers"]["Authorization"], "(redacted)")
        self.assertEqual(params["body"], {"a": 1})
        self.assertEqual(params["namespace"], "prod")

    def test_transformation_parameters_hide_script(self):
        params = present_task_parameters("run_in_sandbox", ("print(1)", {}, {}), {})
        self.assertEqual(params["body_length"], 8)
        self.assertNotIn("print(1)", str(params))
