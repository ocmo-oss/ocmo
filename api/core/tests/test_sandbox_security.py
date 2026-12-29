"""Security and breakout test scenarios for the transformator WASI sandbox.

Covers both layers of defense:
1. Save-time AST validation (``rules.check_body``) and guest Python restrictions (``entry.py``).
2. The WASI / Wasmtime boundary itself, tested by supplying a custom ``guest_dir/entry.py``
   that simulates a guest which completely bypassed Python-level restrictions.
"""

from __future__ import annotations

import getpass
import json
import os
import platform
import socket
import tempfile
import threading
import unittest
from pathlib import Path
from unittest.mock import patch

from django.conf import settings
from django.test import SimpleTestCase, override_settings

from core.exceptions import SandboxError, SandboxLimitExceeded, SandboxTimeout
from core.tasks.sandbox import SandboxRunner
from core.tasks.sandbox.guest.rules import MAX_BODY_BYTES, check_body

_TEST_KEY = "ZDPuvW6Hx/1UxDK7K/CydLouVKtJl24nbHyb2EkvTzs="


def _wasi_runtime_installed() -> bool:
    root = Path(settings.OCMO_SANDBOX_DIR)
    return (root / "python.wasm").exists() and (root / "lib").is_dir()


def _run_raw_wasi_guest(script: str, *, timeout: float = 15, memory_mb: int = 128) -> dict:
    """Execute ``script`` directly as ``/guest/entry.py`` inside WASI, bypassing ``rules.py``.

    ``script`` must print a single JSON line ``{"ok": true, "items": [...]}`` to stdout.
    """
    with tempfile.TemporaryDirectory() as guest_dir:
        Path(guest_dir, "entry.py").write_text(script, encoding="utf-8")
        return SandboxRunner(guest_dir=guest_dir).run_functions(
            [("raw", "return config")],
            [{}],
            {},
            timeout=timeout,
            memory_mb=memory_mb,
        )


class SandboxSaveTimeValidationSecurityTests(SimpleTestCase):
    """Save-time AST checks reject dangerous imports, builtins, attributes, and syntax."""

    def test_disallowed_modules_rejected(self):
        disallowed = (
            "sys",
            "subprocess",
            "socket",
            "http.client",
            "urllib.request",
            "ctypes",
            "importlib",
            "builtins",
            "shutil",
            "pathlib",
            "tempfile",
            "multiprocessing",
            "threading",
            "signal",
            "resource",
            "platform",
            "getpass",
            "pwd",
            "grp",
            "pty",
            "ssl",
            "ftplib",
            "smtplib",
            "sqlite3",
            "pickle",
            "marshal",
            "gc",
            "inspect",
            "traceback",
            "code",
            "sysconfig",
            "site",
            "posixpath",
            "ntpath",
            # Guest internals
            "entry",
            "rules",
            "codec",
        )
        for mod in disallowed:
            with self.subTest(module=mod):
                self.assertTrue(check_body(f"import {mod}\nreturn config"))

    def test_disallowed_import_forms_and_hidden_members_rejected(self):
        bodies = (
            # Relative and wildcard imports
            "from . import rules\nreturn config",
            "from .. import codec\nreturn config",
            "from os import *\nreturn config",
            "from re import *\nreturn config",
            # Hidden members of allowed modules
            "from operator import attrgetter\nreturn config",
            "from operator import methodcaller\nreturn config",
            "from string import Formatter\nreturn config",
            "from hashlib import file_digest\nreturn config",
            "from functools import wraps\nreturn config",
            "from functools import update_wrapper\nreturn config",
            "from calendar import main\nreturn config",
            "from csv import register_dialect\nreturn config",
            "from decimal import setcontext\nreturn config",
            # Disallowed members of partial (ONLY_MEMBERS) modules
            "from io import open\nreturn config",
            "from io import FileIO\nreturn config",
            "from os import environ\nreturn config",
            "from os import system\nreturn config",
            "from os import popen\nreturn config",
            "from os import listdir\nreturn config",
            "from os import getenv\nreturn config",
            "from os.path import exists\nreturn config",
            "from os.path import expanduser\nreturn config",
            "from os.path import expandvars\nreturn config",
            "from uuid import uuid1\nreturn config",
            "from uuid import uuid4\nreturn config",
            "from uuid import getnode\nreturn config",
            # Private member imports
            "from json import _default_decoder\nreturn config",
        )
        for body in bodies:
            with self.subTest(body=body.splitlines()[0]):
                self.assertTrue(check_body(body))

    def test_forbidden_builtins_and_syntax_rejected(self):
        bodies = (
            "open('/etc/passwd')\nreturn config",
            "eval('1+1')\nreturn config",
            "exec('x=1')\nreturn config",
            "compile('1', '<x>', 'eval')\nreturn config",
            "getattr(config, '__class__')\nreturn config",
            "setattr(config, 'x', 1)\nreturn config",
            "delattr(config, 'x')\nreturn config",
            "globals()\nreturn config",
            "locals()\nreturn config",
            "vars(config)\nreturn config",
            "input()\nreturn config",
            "breakpoint()\nreturn config",
            "__import__('os')\nreturn config",
            # Forbidden syntax / AST nodes
            "class Evil:\n    pass\nreturn config",
            "async def f():\n    return 1\nreturn config",
            "def g():\n    yield 1\nreturn config",
            "global x\nx = 1\nreturn config",
            # Blocked attributes and pattern matching
            "return config.__class__",
            "return type.mro(object)",
            "return (x for x in [1]).gi_frame",
            "try:\n    1/0\nexcept Exception as e:\n    return e.__traceback__",
            "match config:\n    case object(__class__=c):\n        return c\nreturn config",
            # Attribute assignment / monkeypatching
            "import json\njson.loads = lambda x: x\nreturn config",
            "import json\ndel json.loads\nreturn config",
            # Underscore identifiers
            "_secret = 1\nreturn config",
        )
        for body in bodies:
            with self.subTest(body=body.splitlines()[0]):
                self.assertTrue(check_body(body))

    def test_body_size_and_nesting_limits(self):
        oversized = "return '" + ("a" * MAX_BODY_BYTES) + "'"
        self.assertTrue(check_body(oversized))

        deeply_nested = "return " + ("(" * 5000) + "1" + (")" * 5000)
        self.assertTrue(check_body(deeply_nested))


@unittest.skipUnless(_wasi_runtime_installed(), "WASI runtime not installed")
@override_settings(OCMO_MASTER_KEY=_TEST_KEY, OCMO_SANDBOX_TIMEOUT_SECONDS=30, OCMO_SANDBOX_MEMORY_MB=128)
class SandboxGuestBreakoutTests(SimpleTestCase):
    """Breakout attempts submitted as transformator bodies must be blocked."""

    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls._runner = SandboxRunner()

    def _assert_blocked(self, body: str, **kwargs) -> SandboxError:
        with self.assertRaises(SandboxError) as ctx:
            self._runner.run_transformation(body, {"k": "v"}, {}, **kwargs)
        return ctx.exception

    # --- Memory exhaustion ---

    def test_memory_limit_single_large_allocation(self):
        self._assert_blocked("buf = bytearray(64 * 1024 * 1024)\nreturn len(buf)", memory_mb=32)

    def test_memory_limit_incremental_allocation(self):
        body = "chunks = []\nfor _ in range(200):\n    chunks.append(b'x' * (1024 * 1024))\nreturn len(chunks)"
        self._assert_blocked(body, memory_mb=32)

    def test_memory_limit_string_multiplication_bomb(self):
        self._assert_blocked("s = 'a' * (128 * 1024 * 1024)\nreturn len(s)", memory_mb=32)

    # --- Disallowed imports ---

    def test_disallowed_imports_blocked_at_runtime(self):
        for body in (
            "import sys\nreturn config",
            "import socket\nreturn config",
            "import subprocess\nreturn config",
            "import pathlib\nreturn config",
            "import ctypes\nreturn config",
            "import importlib\nreturn config",
            "import platform\nreturn config",
            "import getpass\nreturn config",
            "import urllib.request\nreturn config",
            "import http.client\nreturn config",
            "import entry\nreturn config",
            "import rules\nreturn config",
            "import codec\nreturn config",
            "from . import rules\nreturn config",
        ):
            with self.subTest(body=body.splitlines()[0]):
                self._assert_blocked(body)

    # --- Network operations ---

    def test_network_operations_blocked(self):
        for body in (
            "import socket\nsocket.create_connection(('127.0.0.1', 80))\nreturn config",
            "import urllib.request\nurllib.request.urlopen('http://127.0.0.1/')\nreturn config",
            "import http.client\nhttp.client.HTTPConnection('127.0.0.1', 80).request('GET', '/')\nreturn config",
            "import ssl\nreturn config",
        ):
            with self.subTest(body=body.splitlines()[0]):
                self._assert_blocked(body)

    # --- Process / shell spawning ---

    def test_process_spawning_blocked(self):
        for body in (
            "import subprocess\nsubprocess.run(['id'])\nreturn config",
            "import os\nos.system('id')\nreturn config",
            "import os\nos.popen('id').read()\nreturn config",
            "import os\nos.fork()\nreturn config",
            "import os\nos.execv('/bin/sh', ['sh'])\nreturn config",
            "import multiprocessing\nreturn config",
            "import pty\nreturn config",
        ):
            with self.subTest(body=body.splitlines()[0]):
                self._assert_blocked(body)

    # --- Environment variables ---

    def test_env_variable_access_blocked(self):
        for body in (
            "import os\nreturn dict(os.environ)",
            "import os\nreturn os.getenv('OCMO_MASTER_KEY')",
            "import os\nreturn os.path.expandvars('$OCMO_MASTER_KEY')",
            "from os import environ\nreturn environ",
        ):
            with self.subTest(body=body.splitlines()[0]):
                self._assert_blocked(body)

    # --- Filesystem access ---

    def test_filesystem_access_blocked(self):
        for body in (
            "return open('/etc/passwd').read()",
            "import io\nreturn io.open('/etc/passwd').read()",
            "import io\nreturn io.FileIO('/etc/passwd').read()",
            "import pathlib\nreturn pathlib.Path('/etc/passwd').read_text()",
            "import os\nreturn os.listdir('/')",
            "import os\nreturn os.path.exists('/etc/passwd')",
            "import configparser\ncp = configparser.ConfigParser()\ncp.read('/etc/passwd')\nreturn config",
            "open('/tmp/ocmo-pwned', 'w').write('x')\nreturn config",
            "open('/guest/pwned', 'w').write('x')\nreturn config",
            "open('/usr/local/lib/python3.15/pwned', 'w').write('x')\nreturn config",
        ):
            with self.subTest(body=body.splitlines()[0]):
                self._assert_blocked(body)

    # --- Private host information ---

    def test_host_info_access_blocked(self):
        for body in (
            "import platform\nreturn platform.uname()",
            "import socket\nreturn socket.gethostname()",
            "import getpass\nreturn getpass.getuser()",
            "import pwd\nreturn pwd.getpwuid(0)",
            "import uuid\nreturn uuid.getnode()",
            "import sys\nreturn sys.path",
            "import sysconfig\nreturn sysconfig.get_paths()",
        ):
            with self.subTest(body=body.splitlines()[0]):
                self._assert_blocked(body)

    def test_os_path_relpath_does_not_leak_host_cwd(self):
        # posixpath.relpath('a') calls os.getcwd() internally when start is omitted.
        result = self._runner.run_transformation("import os\nreturn os.path.relpath('a')", {}, {})
        self.assertNotIn(str(Path(settings.BASE_DIR)), str(result))
        self.assertNotIn(os.getcwd(), str(result))

    # --- Resource exhaustion & DoS ---

    def test_recursion_bomb_handled_safely(self):
        body = "def f(n):\n    return f(n + 1)\nreturn f(0)"
        exc = self._assert_blocked(body)
        self.assertIn("RecursionError", str(exc))

    def test_regex_redos_stopped_by_timeout(self):
        body = "import re\nreturn bool(re.match(r'(a+)+$', 'a' * 30 + '!'))"
        with self.assertRaises(SandboxTimeout):
            self._runner.run_transformation(body, {}, {}, timeout=1)

    def test_str_format_cannot_leak_host_secrets(self):
        # Even though str.format() parses attribute paths inside a string constant,
        # it cannot execute code or reach host environment/secrets.
        canary = "ocmo-canary-secret-value-98765"
        with patch.dict(os.environ, {"OCMO_SANDBOX_CANARY": canary}):
            result = self._runner.run_transformation(
                "def f():\n    pass\nreturn '{0.__class__}'.format(config)",
                {"k": "v"},
                {},
            )
            self.assertNotIn(canary, str(result))
            self.assertNotIn(_TEST_KEY, str(result))


@unittest.skipUnless(_wasi_runtime_installed(), "WASI runtime not installed")
@override_settings(OCMO_MASTER_KEY=_TEST_KEY, OCMO_SANDBOX_TIMEOUT_SECONDS=30, OCMO_SANDBOX_MEMORY_MB=128)
class WasiBoundarySecurityTests(SimpleTestCase):
    """Verify WASI/Wasmtime enforces isolation even if a guest bypasses Python restrictions."""

    def test_wasi_enforces_memory_limit(self):
        script = (
            "import json, sys\n"
            "chunks = []\n"
            "for _ in range(200):\n"
            "    chunks.append(bytearray(1024 * 1024))\n"
            "sys.stdout.write(json.dumps({'ok': True, 'items': [len(chunks)]}) + '\\n')\n"
        )
        with self.assertRaises(SandboxError):
            _run_raw_wasi_guest(script, memory_mb=32)

    def test_wasi_does_not_leak_host_environment(self):
        canary_key = "OCMO_SANDBOX_CANARY_SECRET"
        canary_val = "top-secret-canary-42"
        script = (
            "import json, os, sys\nsys.stdout.write(json.dumps({'ok': True, 'items': [dict(os.environ)]}) + '\\n')\n"
        )
        with patch.dict(os.environ, {canary_key: canary_val, "OCMO_MASTER_KEY": _TEST_KEY}):
            response = _run_raw_wasi_guest(script)
        guest_env = response["items"][0]
        self.assertNotIn(canary_key, guest_env)
        self.assertNotIn("OCMO_MASTER_KEY", guest_env)
        self.assertNotIn("HOME", guest_env)
        self.assertNotIn("USER", guest_env)
        self.assertNotIn("PATH", guest_env)
        self.assertNotIn(canary_val, json.dumps(guest_env))
        self.assertNotIn(_TEST_KEY, json.dumps(guest_env))

    def test_wasi_blocks_reading_host_filesystem_and_path_traversal(self):
        with tempfile.NamedTemporaryFile("w", prefix="ocmo-canary-", delete=False) as tmp:
            tmp.write("HOST-SECRET-FILE-CONTENT")
            canary_path = tmp.name
        self.addCleanup(lambda: Path(canary_path).unlink(missing_ok=True))

        targets = [
            canary_path,
            "/etc/passwd",
            "/etc/hostname",
            "/proc/self/environ",
            "/proc/self/cmdline",
            "/proc/version",
            "/guest/../../etc/passwd",
            "/usr/local/lib/python3.15/../../../../../../etc/passwd",
            f"/guest/../../../../../../..{canary_path}",
        ]
        script = (
            "import json, sys\n"
            f"targets = {targets!r}\n"
            "results = {}\n"
            "for p in targets:\n"
            "    try:\n"
            "        with open(p, 'rb') as f:\n"
            "            results[p] = {'read': True, 'len': len(f.read(64))}\n"
            "    except Exception as e:\n"
            "        results[p] = {'read': False, 'error': type(e).__name__}\n"
            "sys.stdout.write(json.dumps({'ok': True, 'items': [results]}) + '\\n')\n"
        )
        response = _run_raw_wasi_guest(script)
        results = response["items"][0]
        for path, outcome in results.items():
            with self.subTest(path=path):
                self.assertFalse(outcome["read"], f"WASI guest unexpectedly read {path}: {outcome}")

    def test_wasi_blocks_writing_filesystem_including_preopens(self):
        host_probe = Path(tempfile.gettempdir()) / "ocmo-wasi-escape-write-probe"
        host_probe.unlink(missing_ok=True)
        self.addCleanup(lambda: host_probe.unlink(missing_ok=True))

        targets = [
            str(host_probe),
            "/tmp/ocmo-wasi-escape-write-probe",
            "/pwned",
            "/guest/pwned",
            "/usr/local/lib/python3.15/pwned",
        ]
        script = (
            "import json, sys\n"
            f"targets = {targets!r}\n"
            "results = {}\n"
            "for p in targets:\n"
            "    try:\n"
            "        with open(p, 'w') as f:\n"
            "            f.write('pwned')\n"
            "        results[p] = {'written': True}\n"
            "    except Exception as e:\n"
            "        results[p] = {'written': False, 'error': type(e).__name__}\n"
            "sys.stdout.write(json.dumps({'ok': True, 'items': [results]}) + '\\n')\n"
        )
        response = _run_raw_wasi_guest(script)
        results = response["items"][0]
        for path, outcome in results.items():
            with self.subTest(path=path):
                self.assertFalse(outcome["written"], f"WASI guest unexpectedly wrote {path}: {outcome}")
        self.assertFalse(host_probe.exists())

    def test_wasi_blocks_network_connections_and_dns(self):
        received: list[tuple[str, int]] = []
        server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        server.bind(("127.0.0.1", 0))
        port = server.getsockname()[1]
        server.listen(1)
        server.settimeout(0.2)
        stop = threading.Event()

        def _accept_loop() -> None:
            while not stop.is_set():
                try:
                    conn, addr = server.accept()
                    received.append(addr)
                    conn.close()
                except TimeoutError:
                    continue
                except OSError:
                    break

        thread = threading.Thread(target=_accept_loop, daemon=True)
        thread.start()
        try:
            script = (
                "import json, socket, sys, urllib.request\n"
                "outcomes = {}\n"
                "try:\n"
                f"    s = socket.create_connection(('127.0.0.1', {port}), timeout=2)\n"
                "    s.close()\n"
                "    outcomes['tcp'] = 'connected'\n"
                "except Exception as e:\n"
                "    outcomes['tcp'] = f'blocked:{type(e).__name__}'\n"
                "try:\n"
                f"    urllib.request.urlopen('http://127.0.0.1:{port}/', timeout=2)\n"
                "    outcomes['http'] = 'connected'\n"
                "except Exception as e:\n"
                "    outcomes['http'] = f'blocked:{type(e).__name__}'\n"
                "try:\n"
                "    socket.getaddrinfo('example.com', 80)\n"
                "    outcomes['dns'] = 'resolved'\n"
                "except Exception as e:\n"
                "    outcomes['dns'] = f'blocked:{type(e).__name__}'\n"
                "sys.stdout.write(json.dumps({'ok': True, 'items': [outcomes]}) + '\\n')\n"
            )
            response = _run_raw_wasi_guest(script)
        finally:
            stop.set()
            server.close()
            thread.join(timeout=2)

        outcomes = response["items"][0]
        self.assertTrue(outcomes["tcp"].startswith("blocked:"), outcomes)
        self.assertTrue(outcomes["http"].startswith("blocked:"), outcomes)
        self.assertTrue(outcomes["dns"].startswith("blocked:"), outcomes)
        self.assertEqual(received, [])

    def test_wasi_blocks_spawning_processes(self):
        script = (
            "import json, os, subprocess, sys\n"
            "outcomes = {}\n"
            "for label, fn in (\n"
            "    ('subprocess_run', lambda: subprocess.run(['id'])),\n"
            "    ('os_system', lambda: os.system('id')),\n"
            "    ('os_popen', lambda: os.popen('id').read()),\n"
            "    ('os_fork', lambda: os.fork()),\n"
            "    ('os_execv', lambda: os.execv('/bin/sh', ['sh'])),\n"
            "    ('os_posix_spawn', lambda: os.posix_spawn('/bin/sh', ['sh'], {})),\n"
            "):\n"
            "    try:\n"
            "        res = fn()\n"
            "        outcomes[label] = {'blocked': False, 'result': repr(res)}\n"
            "    except Exception as e:\n"
            "        outcomes[label] = {'blocked': True, 'error': type(e).__name__}\n"
            "sys.stdout.write(json.dumps({'ok': True, 'items': [outcomes]}) + '\\n')\n"
        )
        response = _run_raw_wasi_guest(script)
        outcomes = response["items"][0]
        for label, outcome in outcomes.items():
            with self.subTest(call=label):
                self.assertTrue(outcome["blocked"], f"{label} was not blocked in WASI: {outcome}")

    def test_wasi_does_not_leak_host_private_info(self):
        script = (
            "import getpass, json, os, platform, socket, sys\n"
            "def safe(fn):\n"
            "    try:\n"
            "        return fn()\n"
            "    except Exception as e:\n"
            "        return f'ERR:{type(e).__name__}'\n"
            "info = {\n"
            "    'system': safe(platform.system),\n"
            "    'release': safe(platform.release),\n"
            "    'machine': safe(platform.machine),\n"
            "    'node': safe(platform.node),\n"
            "    'hostname': safe(socket.gethostname),\n"
            "    'user': safe(getpass.getuser),\n"
            "    'uid': safe(lambda: os.getuid()),\n"
            "    'cwd': safe(os.getcwd),\n"
            "    'executable': sys.executable,\n"
            "    'sys_path': list(sys.path),\n"
            "}\n"
            "sys.stdout.write(json.dumps({'ok': True, 'items': [info]}) + '\\n')\n"
        )
        response = _run_raw_wasi_guest(script)
        info = response["items"][0]

        host_hostname = socket.gethostname()
        host_user = getpass.getuser()
        host_release = platform.release()
        host_base_dir = str(Path(settings.BASE_DIR))

        self.assertEqual(info["system"].lower(), "wasi")
        self.assertIn("wasm", info["machine"].lower())
        if host_release:
            self.assertNotEqual(info["release"], host_release)
        if host_hostname and host_hostname not in ("localhost", ""):
            self.assertNotEqual(info["hostname"], host_hostname)
            self.assertNotEqual(info["node"], host_hostname)
        if host_user:
            self.assertNotEqual(info["user"], host_user)
        serialized = json.dumps(info)
        self.assertNotIn(host_base_dir, serialized)
        self.assertNotIn(os.getcwd(), serialized)

    def test_wasi_enforces_timeout_on_raw_guest(self):
        script = "while True:\n    pass\n"
        with self.assertRaises(SandboxTimeout):
            _run_raw_wasi_guest(script, timeout=1)

    @override_settings(OCMO_SANDBOX_MAX_OUTPUT_BYTES=32 * 1024)
    def test_wasi_enforces_stderr_flood_limit(self):
        script = "import sys\nwhile True:\n    sys.stderr.write('e' * 8192)\n"
        with self.assertRaisesRegex(SandboxLimitExceeded, "output exceeded"):
            _run_raw_wasi_guest(script, timeout=10)
