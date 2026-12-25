"""Cron grace window and task housekeeping."""

from __future__ import annotations

from datetime import UTC, datetime
from unittest.mock import patch

from django.test import TestCase, override_settings
from rq import Queue
from rq.registry import CanceledJobRegistry, FinishedJobRegistry

from core.managers.tasks import TaskManager
from core.tasks.broker import get_queue, get_redis_connection, reset_for_tests
from core.tasks.cron import enqueue_due_cron_jobs
from core.tasks.jobs_builtin import tasks_housekeeping
from core.tasks.serializer import EncryptedJSONSerializer
from core.tests.task_helpers import echo_task

_TEST_KEY = "ZDPuvW6Hx/1UxDK7K/CydLouVKtJl24nbHyb2EkvTzs="


@override_settings(OCMO_MASTER_KEY=_TEST_KEY, OCMO_TASKS_FAILURE_TTL=120)
class CronTests(TestCase):
    def setUp(self):
        reset_for_tests()
        self.addCleanup(reset_for_tests)

    def test_late_tick_is_enqueued_once(self):
        self.assertEqual(enqueue_due_cron_jobs(now=datetime(2026, 1, 1, 6, 10, tzinfo=UTC)), 1)
        self.assertEqual(enqueue_due_cron_jobs(now=datetime(2026, 1, 1, 6, 14, tzinfo=UTC)), 0)

    def test_tick_outside_grace_window_is_skipped(self):
        self.assertEqual(enqueue_due_cron_jobs(now=datetime(2026, 1, 1, 6, 20, tzinfo=UTC)), 0)


@override_settings(OCMO_MASTER_KEY=_TEST_KEY, OCMO_TASKS_FAILURE_TTL=120)
class HousekeepingTests(TestCase):
    def setUp(self):
        reset_for_tests()
        self.addCleanup(reset_for_tests)

    def _canceled_job(self):
        queue = Queue("default", connection=get_redis_connection(), serializer=EncryptedJSONSerializer)
        job = queue.enqueue("echo_task", "x")
        job.cancel()
        return job.id

    def test_counts_and_removes_expired_entries(self):
        finished = echo_task("x").job_id
        stale, recent = self._canceled_job(), self._canceled_job()
        conn = get_redis_connection()
        queue = get_queue("default")
        conn.zadd(CanceledJobRegistry(queue=queue).key, {stale: 1})
        with patch("core.managers.tasks.backend_supports_inspection", return_value=True):
            self.assertEqual(TaskManager().stats().totals.failed, 1)
        # After stats(): counting a registry also drops its expired entries.
        conn.zadd(FinishedJobRegistry(queue=queue).key, {finished: 1})
        self.assertEqual(tasks_housekeeping.run(), 2)
        self.assertEqual(CanceledJobRegistry(queue=queue).get_job_ids(), [recent])
        self.assertIsNone(queue.fetch_job(stale))
