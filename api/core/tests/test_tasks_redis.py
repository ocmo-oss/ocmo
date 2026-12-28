"""What the task subsystem leaves in the broker, and how it copes when the broker is down."""

from __future__ import annotations

from unittest.mock import patch

from django.test import TestCase, override_settings
from redis.exceptions import ConnectionError as RedisConnectionError

from core.exceptions import TaskFailed
from core.managers.tasks import TaskManager
from core.tasks.broker import get_queue, get_redis_connection, reset_for_tests
from core.tasks.registry import ocmo_task
from core.tests.auth_helpers import authenticated_as

_TEST_KEY = "ZDPuvW6Hx/1UxDK7K/CydLouVKtJl24nbHyb2EkvTzs="
_SECRET = "s3cr3t-token"


@ocmo_task(name="failing_task_test", on_commit=False)
def failing_task(url: str) -> None:
    raise RuntimeError(f"delivery to {url} failed")


@override_settings(OCMO_MASTER_KEY=_TEST_KEY)
class TaskRedisTests(TestCase):
    def setUp(self):
        reset_for_tests()

    def test_arguments_and_traceback_are_not_stored_in_plaintext(self):
        failing_task.using(job_id="leak-check")(f"https://hooks.example.invalid/{_SECRET}")
        conn = get_redis_connection()
        stored = [conn.hgetall("rq:job:leak-check"), conn.xrange("rq:results:leak-check")]
        self.assertEqual(stored[0][b"description"], b"failing_task_test")
        self.assertNotIn(_SECRET, repr(stored))
        # RQ compresses the traceback, so check the decoded value too.
        result = get_queue().fetch_job("leak-check").latest_result()
        self.assertNotIn(_SECRET, result.exc_string)
        with self.assertRaisesRegex(TaskFailed, _SECRET):
            TaskManager().wait("leak-check")

    def test_task_api_returns_503_when_broker_is_down(self):
        admin = {"_type": "user", "email": "admin@example.com"}
        with (
            authenticated_as(admin),
            patch("core.managers.tasks.backend_supports_inspection", return_value=True),
            patch.object(TaskManager, "_iter_jobs", side_effect=RedisConnectionError("down")),
        ):
            resp = self.client.get("/api/v1/tasks/")
        self.assertEqual(resp.status_code, 503)
        self.assertNotIn("test mode", resp.content.decode())
