"""WASI runtime installer checks that do not need the runtime itself."""

from __future__ import annotations

import io
import tempfile
from pathlib import Path
from unittest.mock import patch

from django.test import SimpleTestCase

from core.tasks.sandbox.install import install_sandbox_runtime


class SandboxInstallTests(SimpleTestCase):
    def test_checksum_mismatch_is_rejected_before_extracting(self):
        with tempfile.TemporaryDirectory() as tmp:
            with patch("urllib.request.urlopen", return_value=io.BytesIO(b"tampered")):
                with self.assertRaisesRegex(RuntimeError, "checksum mismatch"):
                    install_sandbox_runtime(Path(tmp))
            self.assertEqual(list(Path(tmp).iterdir()), [])
