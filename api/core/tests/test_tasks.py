"""Async task subsystem tests."""

from __future__ import annotations

from types import SimpleNamespace
from unittest.mock import MagicMock, patch

from django.test import TestCase, override_settings

from core.exceptions import TaskNotCancellable, TaskNotFound
from core.managers.tasks import TaskManager
from core.managers.webhook import WebhookManager
from core.tasks.allowlist import OcmoJob
from core.tasks.broker import OcmoWorker, get_queue, reset_for_tests
from core.tasks.jobs_builtin import run_in_sandbox, tasks_housekeeping
from core.tasks.registry import ocmo_task
from core.tasks.serializer import EncryptedJSONSerializer
from core.tests.task_helpers import echo_task

_TEST_KEY = "ZDPuvW6Hx/1UxDK7K/CydLouVKtJl24nbHyb2EkvTzs="


@override_settings(
    OCMO_MASTER_KEY=_TEST_KEY,
    OCMO_TASKS_RESULT_TTL=60,
    OCMO_TASKS_FAILURE_TTL=120,
    TESTING=True,
)
class TaskSubsystemTests(TestCase):
    def setUp(self):
        reset_for_tests()

    def tearDown(self):
        reset_for_tests()

    def test_call_enqueues_and_runs_once(self):
        result = echo_task("hello").wait(timeout=5)
        self.assertEqual(result, "hello")
        self.assertEqual(len(get_queue("default").finished_job_registry), 1)

    def _deliver(self, task):
        with self.captureOnCommitCallbacks(execute=True):
            handle = task("id", "http://example.com", b"{}", {})
        return get_queue("default").fetch_job(handle.job_id)

    def test_bound_call_records_namespace_in_meta_only(self):
        manager = WebhookManager(SimpleNamespace(name="prod"))
        with patch("requests.post", return_value=MagicMock(ok=True, status_code=200)) as post:
            job = self._deliver(manager.deliver)
        post.assert_called_once()
        self.assertEqual(job.get_status(), "finished")
        self.assertEqual(job.func_name, "deliver_webhook")
        self.assertEqual(len(job.args), 4)
        self.assertEqual(job.kwargs, {})
        info = TaskManager()._job_to_info(job)
        self.assertEqual((info.namespace, info.task_type), ("prod", "Webhook"))

    def test_unbound_call_has_no_namespace(self):
        with patch("requests.post", return_value=MagicMock(ok=True, status_code=200)):
            job = self._deliver(WebhookManager.deliver)
        self.assertNotIn("ocmo_namespace", job.meta)

    def test_call_is_deferred_until_commit(self):
        with patch("requests.post", return_value=MagicMock(ok=True, status_code=200)) as post:
            with self.captureOnCommitCallbacks() as callbacks:
                handle = WebhookManager.deliver("id", "http://example.com", b"{}", {})
            self.assertIsNone(get_queue("default").fetch_job(handle.job_id))
            post.assert_not_called()
            callbacks[0]()
        self.assertEqual(get_queue("default").fetch_job(handle.job_id).get_status(), "finished")

    def test_run_bypasses_queue(self):
        with patch("requests.post", return_value=MagicMock(ok=True, status_code=200)) as post:
            WebhookManager.deliver.run("id", "http://example.com", b"{}", {})
        post.assert_called_once()
        self.assertEqual(len(get_queue("default").finished_job_registry), 0)

    def test_failed_job_keeps_namespace_across_requeue(self):
        manager = WebhookManager(SimpleNamespace(name="prod"))
        with patch("requests.post", side_effect=ConnectionError("connection refused")):
            job = self._deliver(manager.deliver)
            self.assertEqual(job.get_status(), "failed")
            job.requeue()
        job = get_queue("default").fetch_job(job.id)
        self.assertEqual(job.meta["ocmo_namespace"], "prod")

    def test_stateful_function_rejected(self):
        def method(self, value):
            return value

        with self.assertRaises(TypeError):
            ocmo_task(name="stateful_test")(method)

    def test_worker_uses_allowlisting_job_class(self):
        self.assertIs(OcmoWorker.job_class, OcmoJob)

    def test_housekeeping_runs(self):
        result = tasks_housekeeping().wait(timeout=5)
        self.assertIsInstance(result, int)

    def test_sandbox_job_carries_transformator_context_and_logical_failure(self):
        with patch("core.tasks.sandbox.runner.SandboxRunner") as runner_cls:
            runner_cls.return_value.run_functions.return_value = {
                "ok": False,
                "error": "ValueError: nope",
                "line": 4,
            }
            run_in_sandbox.using(
                job_id="sandbox-inspect",
                job_meta={
                    "ocmo_namespace": "prod",
                    "ocmo_config_path": "apps/api",
                    "ocmo_transformators": ["upper", "tag"],
                },
            )([("upper", "return config"), ("tag", "return config")], [{}], {}, False)

        job = get_queue("sandbox").fetch_job("sandbox-inspect")
        self.assertEqual(job.meta["ocmo_namespace"], "prod")
        info = TaskManager()._job_to_info(job)
        self.assertEqual(
            (info.namespace, info.config_path, info.transformators, info.status),
            ("prod", "apps/api", ["upper", "tag"], "failed"),
        )
        self.assertIn("nope", info.error_summary or "")

    def test_kill_horse_without_child_does_not_signal_process_group(self):
        worker = OcmoWorker(
            [get_queue("sandbox")],
            connection=get_queue("sandbox").connection,
            serializer=EncryptedJSONSerializer,
        )
        worker._horse_pid = 0
        with patch("os.killpg") as killpg:
            worker.kill_horse()
        killpg.assert_not_called()

    def test_cancel_started_sandbox_job_is_rejected(self):
        job = MagicMock()
        job.get_status.return_value = "started"
        job.func_name = "run_in_sandbox"
        job.connection = MagicMock()
        with (
            patch.object(TaskManager, "_fetch", return_value=job),
            patch("core.managers.tasks.tasks_run_sync", return_value=False),
            patch("core.managers.tasks.send_stop_job_command") as stop,
        ):
            with self.assertRaises(TaskNotCancellable):
                TaskManager().cancel("sandbox-running")
        stop.assert_not_called()

    @patch("core.managers.tasks.backend_supports_inspection", return_value=True)
    def test_global_stats_count_logical_sandbox_failure_as_failed(self, _inspect):
        with patch("core.tasks.sandbox.runner.SandboxRunner") as runner_cls:
            runner_cls.return_value.run_functions.return_value = {"ok": False, "error": "ValueError: nope", "line": 1}
            run_in_sandbox.using(job_id="sandbox-stats")([("upper", "return config")], [{}], {}, False)
        totals = TaskManager().stats().totals
        self.assertEqual((totals.succeeded, totals.failed), (0, 1))

    def test_encrypted_serializer_roundtrip(self):
        ser = EncryptedJSONSerializer()
        payload = ser.dumps({"hello": 1, "raw": b"abc"})
        roundtrip = ser.loads(payload)
        self.assertEqual(roundtrip["hello"], 1)
        self.assertEqual(roundtrip["raw"], b"abc")

    def test_encrypted_serializer_tamper(self):
        ser = EncryptedJSONSerializer()
        payload = bytearray(ser.dumps({}))
        payload[-1] ^= 0xFF
        with self.assertRaises(Exception):
            ser.loads(bytes(payload))

    def test_unregistered_job_rejected(self):
        queue = get_queue("default")

        def rogue():
            return 1

        job = queue.enqueue(rogue)
        self.assertEqual(job.get_status(), "failed")

    def test_task_wait_not_found(self):
        with self.assertRaises(TaskNotFound):
            TaskManager().wait("missing-job-id", timeout=0.1)

    def test_bytes_roundtrip_in_job(self):
        from core.tests.task_helpers import bytes_task

        self.assertEqual(bytes_task(b"abc").wait(timeout=5), 3)
