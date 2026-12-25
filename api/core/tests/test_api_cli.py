"""Tests for the ocmo-api management CLI."""

from unittest.mock import patch

from click.testing import CliRunner
from django.test import TestCase, override_settings

from core.tasks.broker import reset_for_tests
from core.tests.task_helpers import echo_task
from ocmoapi.cli import _gunicorn_argv, cli


class OcmoApiCliTests(TestCase):
    def test_migrate_applies_migrations(self):
        runner = CliRunner()
        with patch("django.core.management.call_command") as call_command:
            result = runner.invoke(cli, ["migrate", "--noinput"])
        self.assertEqual(result.exit_code, 0, result.output)
        call_command.assert_called_once_with("migrate", interactive=False)

    def test_migrate_interactive_by_default(self):
        runner = CliRunner()
        with patch("django.core.management.call_command") as call_command:
            result = runner.invoke(cli, ["migrate"])
        self.assertEqual(result.exit_code, 0, result.output)
        call_command.assert_called_once_with("migrate", interactive=True)

    def test_gunicorn_argv_uses_wsgi_application(self):
        argv = _gunicorn_argv("127.0.0.1:9000", 2, 60)
        self.assertIn("ocmoapi.wsgi:application", argv)
        self.assertIn("--bind", argv)
        self.assertIn("127.0.0.1:9000", argv)
        self.assertIn("--workers", argv)
        self.assertIn("2", argv)
        self.assertIn("--timeout", argv)
        self.assertIn("60", argv)

    @override_settings(OCMO_MASTER_KEY="ZDPuvW6Hx/1UxDK7K/CydLouVKtJl24nbHyb2EkvTzs=")
    def test_tasks_list_prints_jobs(self):
        reset_for_tests()
        self.addCleanup(reset_for_tests)
        handle = echo_task("hello")
        with patch("core.managers.tasks.backend_supports_inspection", return_value=True):
            result = CliRunner().invoke(cli, ["tasks", "list", "--status", "finished", "--limit", "5"])
        self.assertEqual(result.exit_code, 0, result.output)
        self.assertIn(handle.job_id, result.output)

    def test_serve_execs_gunicorn(self):
        runner = CliRunner()
        with patch("os.execvp") as execvp:
            result = runner.invoke(cli, ["serve", "--bind", "127.0.0.1:9001", "--workers", "1", "--timeout", "30"])
        self.assertEqual(result.exit_code, 0, result.output)
        argv = execvp.call_args[0][1]
        self.assertIn("ocmoapi.wsgi:application", argv)
        self.assertIn("127.0.0.1:9001", argv)
