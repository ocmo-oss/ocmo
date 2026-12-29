"""Task listing and totals once there are more jobs than the scan window."""

from __future__ import annotations

from unittest.mock import patch

from django.test import TestCase, override_settings
from rq import Queue

from core.managers.tasks import TaskManager
from core.tasks.broker import get_redis_connection, reset_for_tests
from core.tasks.serializer import EncryptedJSONSerializer
from core.tests.task_helpers import echo_task

_TEST_KEY = "ZDPuvW6Hx/1UxDK7K/CydLouVKtJl24nbHyb2EkvTzs="


@override_settings(OCMO_MASTER_KEY=_TEST_KEY)
@patch("core.managers.tasks.SCAN_LIMIT_PER_REGISTRY", 2)
@patch("core.managers.tasks.backend_supports_inspection", return_value=True)
class TaskScanWindowTests(TestCase):
    def setUp(self):
        reset_for_tests()
        self.addCleanup(reset_for_tests)

    def _finished(self, queue: str) -> list[str]:
        # Registry scores are expiry times, so a growing TTL gives a deterministic age order.
        return [echo_task.using(queue=queue, result_ttl=100 + i)("x").job_id for i in range(4)]

    def test_newest_finished_jobs_listed_on_every_queue(self, _inspect):
        default, sandbox = self._finished("default"), self._finished("sandbox")
        listed = {item.id for item in TaskManager().list().items}
        self.assertEqual(listed, set(default[-2:] + sandbox[-2:]))

    def test_newest_queued_jobs_listed(self, _inspect):
        queue = Queue("default", connection=get_redis_connection(), serializer=EncryptedJSONSerializer)
        ids = [queue.enqueue("echo_task", "x").id for _ in range(4)]
        listed = {item.id for item in TaskManager().list(status="queued").items}
        self.assertEqual(listed, set(ids[-2:]))

    def test_totals_are_not_capped_by_the_window(self, _inspect):
        self._finished("default")
        self.assertEqual(TaskManager().stats().totals.succeeded, 4)

    def test_stats_namespace_totals_match_scan_window(self, _inspect):
        for i in range(2):
            echo_task.using(
                job_meta={"ocmo_namespace": "ns-b"},
                result_ttl=100 + i,
            )("x")
        for i in range(2):
            echo_task.using(
                job_meta={"ocmo_namespace": "ns-a"},
                result_ttl=200 + i,
            )("x")
        overview = TaskManager().stats(namespace="ns-a")
        self.assertEqual(overview.totals.succeeded, 2)
        self.assertEqual(overview.namespaces, ["ns-a"])
        self.assertEqual(len(overview.task_types), 1)
