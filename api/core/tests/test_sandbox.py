"""WASI sandbox runner tests."""

from __future__ import annotations

import tempfile
import unittest
from datetime import UTC, date, datetime
from pathlib import Path

from django.conf import settings
from django.test import SimpleTestCase, override_settings

from core.exceptions import SandboxError
from core.tasks.sandbox import SandboxRunner
from core.tasks.sandbox.guest.rules import ALLOWED_MODULES, MAX_PRINT_BYTES, check_body

_TEST_KEY = "ZDPuvW6Hx/1UxDK7K/CydLouVKtJl24nbHyb2EkvTzs="


def _wasi_runtime_installed() -> bool:
    root = Path(settings.OCMO_SANDBOX_DIR)
    return (root / "python.wasm").exists() and (root / "lib").is_dir()


@unittest.skipUnless(_wasi_runtime_installed(), "WASI runtime not installed")
@override_settings(OCMO_MASTER_KEY=_TEST_KEY, OCMO_SANDBOX_TIMEOUT_SECONDS=30, OCMO_SANDBOX_MEMORY_MB=128)
class SandboxRuntimeTests(SimpleTestCase):
    def test_transform_config(self):
        body = "config['encoding'] = config.get('encoding', 'utf8').upper()\nreturn config"
        result = SandboxRunner().run_transformation(body, {"encoding": "utf8"}, {})
        self.assertEqual(result["encoding"], "UTF8")

    @override_settings(OCMO_SANDBOX_MAX_OUTPUT_BYTES=64)
    def test_output_limit(self):
        from core.exceptions import SandboxLimitExceeded

        with self.assertRaisesRegex(SandboxLimitExceeded, "output exceeded"):
            SandboxRunner().run_transformation("return {'x': 'a' * 1000}", {}, {})

    @override_settings(OCMO_SANDBOX_MAX_OUTPUT_BYTES=64 * 1024)
    def test_output_limit_stops_a_running_guest(self):
        from core.exceptions import SandboxLimitExceeded

        # A guest that escaped the language restrictions and writes forever.
        with tempfile.TemporaryDirectory() as guest_dir:
            Path(guest_dir, "entry.py").write_text("import sys\nwhile True:\n    sys.stdout.write('x' * 8192)\n")
            with self.assertRaisesRegex(SandboxLimitExceeded, "output exceeded"):
                SandboxRunner(guest_dir=guest_dir).run_transformation("return config", {}, {}, timeout=20)

    def test_open_fails(self):
        body = "open('/etc/passwd')\nreturn config"
        with self.assertRaises(SandboxError):
            SandboxRunner().run_transformation(body, {}, {})

    def test_timeout(self):
        body = "while True:\n    pass\nreturn config"
        from core.exceptions import SandboxTimeout

        with self.assertRaises(SandboxTimeout):
            SandboxRunner().run_transformation(body, {}, {}, timeout=1)


@unittest.skipUnless(_wasi_runtime_installed(), "WASI runtime not installed")
@override_settings(OCMO_MASTER_KEY=_TEST_KEY, OCMO_SANDBOX_TIMEOUT_SECONDS=30, OCMO_SANDBOX_MEMORY_MB=128)
class SandboxIsolationTests(SimpleTestCase):
    """Dangerous guest bodies must fail inside WASM, not on the host."""

    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls._runner = SandboxRunner()

    def _assert_blocked(self, body: str) -> None:
        with self.assertRaises(SandboxError):
            self._runner.run_transformation(body, {}, {})

    def test_legit_transform(self):
        body = "return {**config, 'ok': True}"
        result = self._runner.run_transformation(body, {"x": 1}, {})
        self.assertEqual(result, {"x": 1, "ok": True})

    def test_import_blocked_in_guest(self):
        self._assert_blocked("import subprocess\nreturn config")

    def test_dunder_import_blocked(self):
        self._assert_blocked("__import__('os')\nreturn config")

    def test_open_host_fs_blocked(self):
        self._assert_blocked("open('/etc/passwd').read()\nreturn config")

    def test_write_under_stdlib_preopen_blocked(self):
        self._assert_blocked("open('/usr/local/lib/python3.15/pwned','w').write('x')\nreturn config")

    def test_socket_blocked(self):
        self._assert_blocked("__import__('socket').socket().connect(('127.0.0.1', 80))\nreturn config")

    def test_subprocess_style_os_system_blocked(self):
        self._assert_blocked("__import__('os').system('id')\nreturn config")

    def test_exec_eval_blocked(self):
        self._assert_blocked("exec('import os')\nreturn config")
        self._assert_blocked("eval('1')\nreturn config")

    def test_every_allowed_module_works_in_the_guest(self):
        names = sorted(ALLOWED_MODULES)
        body = "".join(f"import {name}\n" for name in names) + "return config"
        self.assertEqual(self._runner.run_transformation(body, {"x": 1}, {}), {"x": 1})

    def test_stdlib_calls_that_import_internally(self):
        body = (
            "import datetime, urllib.parse\n"
            "from urllib import parse\n"
            "day = datetime.datetime.strptime('2020-01-02', '%Y-%m-%d').date()\n"
            "return [day, urllib.parse.urlencode({'a': 'b c'}), parse.quote(' ')]"
        )
        self.assertEqual(self._runner.run_transformation(body, {}, {}), [date(2020, 1, 2), "a=b+c", "%20"])

    def test_value_types_survive_the_round_trip(self):
        value = {
            "when": datetime(2020, 1, 2, 3, 4, tzinfo=UTC),
            "day": date(2020, 1, 2),
            "raw": b"\x00\xff",
            "tags": {"a", "b"},
            1: [("k", "v")],
            "$ocmo": "literal",
            "text": "line one\nline two",
        }
        self.assertEqual(self._runner.run_transformation("return config", value, {}), value)

    def test_raised_message_reaches_caller(self):
        with self.assertRaisesRegex(SandboxError, "ValueError: replicas must be positive"):
            self._runner.run_transformation("raise ValueError('replicas must be positive')", {}, {})

    def test_functions_share_no_state_and_run_in_order(self):
        result = self._runner.run_functions(
            [
                ("first", "context['seen'] = True\nreturn config + [context['seen']]"),
                ("second", "return config + [context.get('seen')]"),
            ],
            [[], [0]],
            {},
        )
        self.assertEqual(result["items"], [[True, None], [0, True, None]])

    def test_failure_names_function_and_line(self):
        result = self._runner.run_functions(
            [("ok", "return config"), ("broken", "x = 1\nreturn config['missing']")], [{}], {}
        )
        self.assertEqual((result["function"], result["line"]), ("broken", 2))

    def test_proxy_and_frame_escapes_blocked(self):
        self._assert_blocked("import re\nreturn re.enum.sys.modules")
        self._assert_blocked("import string\nreturn string.Formatter().get_field('0.x', [config], {})")
        self._assert_blocked("return (i for i in [1]).gi_frame.f_back.f_globals")
        self._assert_blocked("import operator\nreturn operator.attrgetter('__class__')(config)")
        self._assert_blocked("import configparser\nconfigparser.ConfigParser().read('/guest/entry.py')\nreturn 1")
        self._assert_blocked("import io\nreturn io.open('/guest/entry.py').read()")
        self._assert_blocked("return ().__class__.__base__.__subclasses__()")

    def test_returning_none_is_an_error(self):
        with self.assertRaisesRegex(SandboxError, "Returned None"):
            self._runner.run_transformation("return None", {}, {})

    def test_os_path_helpers(self):
        body = (
            "import os\n"
            "import os.path\n"
            "from os import path, sep\n"
            "from os.path import splitext\n"
            "full = os.path.join('a', 'b', 'c.yaml')\n"
            "parts = [full, path.dirname(full), splitext(full)[1]]\n"
            "return parts + [path.relpath(full, 'a'), path.normpath('a//b/..'), sep]"
        )
        self.assertEqual(
            self._runner.run_transformation(body, {}, {}), ["a/b/c.yaml", "a/b", ".yaml", "b/c.yaml", "a", "/"]
        )

    def test_os_beyond_path_helpers_is_unreachable(self):
        for body in (
            "import os\nreturn os.environ",
            "import os\nreturn os.system('id')",
            "import os\nreturn os.path.exists('/guest')",
            "import os.path\nreturn os.getcwd()",
            "import os\nreturn os.path.os",
            "import os\nreturn os.path.expandvars('$HOME')",
        ):
            with self.subTest(body=body):
                self._assert_blocked(body)

    def test_os_import_forms_checked_on_save(self):
        for body in (
            "from os import environ\nreturn config",
            "from os.path import exists\nreturn config",
            "from os import *\nreturn config",
            "import posixpath\nreturn config",
        ):
            with self.subTest(body=body):
                self.assertTrue(check_body(body))

    def _run(self, body: str, **kwargs):
        return self._runner.run_functions([("fn", body)], [{}], {}, **kwargs)

    def test_print_is_captured(self):
        body = "print('a', 1, sep='-')\nprint({'x': 'ї'}, end='!')\nreturn config"

        result = self._run(body, capture_output=True)

        self.assertEqual((result["ok"], result["items"]), (True, [{}]))
        self.assertEqual((result["output"], result["output_truncated"]), ("a-1\n{'x': 'ї'}!", False))

    def test_print_is_discarded_without_capture(self):
        result = self._run("print('secret')\nreturn config")

        self.assertEqual(result, {"ok": True, "items": [{}]})

    def test_print_cannot_forge_the_response(self):
        body = "print('{\"ok\": false}')\nreturn config"

        self.assertTrue(self._run(body, capture_output=True)["ok"])

    def test_print_into_a_buffer(self):
        body = "import io\nbuffer = io.StringIO()\nprint('x', file=buffer)\nreturn buffer.getvalue()"

        result = self._run(body, capture_output=True)

        self.assertEqual((result["items"], result["output"]), (["x\n"], ""))

    def test_print_output_is_truncated(self):
        result = self._run("for i in range(100):\n    print('x' * 1000)\nreturn config", capture_output=True)

        self.assertTrue(result["ok"])
        self.assertTrue(result["output_truncated"])
        self.assertEqual(len(result["output"]), MAX_PRINT_BYTES)

    def test_output_survives_an_exception_and_a_timeout(self):
        from core.exceptions import SandboxTimeout

        raised = self._run("print('before')\nraise ValueError('boom')", capture_output=True)
        self.assertEqual((raised["ok"], raised["output"]), (False, "before\n"))

        with self.assertRaises(SandboxTimeout) as caught:
            self._run("print('before')\nwhile True:\n    pass\nreturn config", capture_output=True, timeout=2)
        self.assertEqual(caught.exception.output, "before\n")
