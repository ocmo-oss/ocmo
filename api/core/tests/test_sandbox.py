"""WASI sandbox runner tests."""

from __future__ import annotations

import unittest
from pathlib import Path

from django.conf import settings
from django.test import SimpleTestCase, override_settings

from core.exceptions import SandboxError
from core.tasks.sandbox import SandboxRunner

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

        # Escapes the restricted builtins to write in an endless loop.
        body = (
            "for c in ().__class__.__base__.__subclasses__():\n"
            "    if c.__name__ == '_wrap_close':\n"
            "        out = c.__init__.__globals__['sys'].stdout\n"
            "while True:\n"
            "    out.write('x' * 8192)"
        )
        with self.assertRaisesRegex(SandboxLimitExceeded, "output exceeded"):
            SandboxRunner().run_transformation(body, {}, {}, timeout=20)

    def test_open_fails(self):
        body = "open('/etc/passwd')\nreturn config"
        with self.assertRaises(SandboxError):
            SandboxRunner().run_transformation(body, {}, {})

    def test_timeout(self):
        body = "while True:\n    pass"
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
        self._assert_blocked("import os\nreturn config")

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
