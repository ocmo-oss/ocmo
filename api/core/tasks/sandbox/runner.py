"""WASI sandbox runner for config transformations."""

from __future__ import annotations

import json
import logging
import shutil
import tempfile
import threading
import time
from pathlib import Path
from typing import Any

from django.conf import settings

from ...exceptions import SandboxError, SandboxLimitExceeded, SandboxTimeout

logger = logging.getLogger(__name__)

CPYTHON_WASI_RELEASE = "v3.15.2"
CPYTHON_WASI_URL_ASSETS = (
    "https://github.com/brettcannon/cpython-wasi-build/releases/download/"
    f"{CPYTHON_WASI_RELEASE}/python-3.15.2-wasi_sdk-33.zip"
)
# Update together with the URL; matches the digest GitHub publishes for the release asset.
CPYTHON_WASI_SHA256 = "b8a63559c56760bbdc310dedb74fd69d10bcbafae26b705bea0ad353ad256888"


class SandboxRunner:
    def __init__(self, *, sandbox_dir: str | Path | None = None) -> None:
        if sandbox_dir is not None:
            self.sandbox_dir = Path(sandbox_dir)
        else:
            self.sandbox_dir = Path(str(getattr(settings, "OCMO_SANDBOX_DIR", "/opt/ocmo/wasm")))

    def _require_runtime(self) -> tuple[Path, Path, Path]:
        wasm = self.sandbox_dir / "python.wasm"
        lib = self.sandbox_dir / "lib"
        guest = self.sandbox_dir / "guest" / "entry.py"
        if not wasm.exists():
            raise SandboxError(f"WASI runtime missing under {self.sandbox_dir}; run `ocmo-api sandbox install`")
        if not guest.exists():
            packaged = Path(__file__).resolve().parent / "guest" / "entry.py"
            guest.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(packaged, guest)
        if not lib.exists():
            raise SandboxError(f"WASI lib dir missing at {lib}")
        # Use the wasm module directly (epoch interruption is configured on the Engine).
        return wasm, lib, guest

    def run_transformation(
        self,
        body: str,
        config: dict[str, Any],
        context: dict[str, Any],
        *,
        timeout: float | None = None,
        memory_mb: int | None = None,
    ) -> dict[str, Any]:
        return self._run_wasi(body, config, context, timeout=timeout, memory_mb=memory_mb)

    def _run_wasi(
        self,
        body: str,
        config: dict[str, Any],
        context: dict[str, Any],
        *,
        timeout: float | None,
        memory_mb: int | None,
    ) -> dict[str, Any]:
        try:
            import wasmtime
        except ImportError as exc:
            raise SandboxError("wasmtime is not installed") from exc

        module_path, lib_dir, guest_entry = self._require_runtime()
        timeout = timeout if timeout is not None else float(getattr(settings, "OCMO_SANDBOX_TIMEOUT_SECONDS", 10))
        memory_mb = memory_mb if memory_mb is not None else int(getattr(settings, "OCMO_SANDBOX_MEMORY_MB", 128))
        max_output = int(getattr(settings, "OCMO_SANDBOX_MAX_OUTPUT_BYTES", 1024 * 1024))

        config_obj = wasmtime.Config()
        config_obj.epoch_interruption = True
        engine = wasmtime.Engine(config_obj)
        store = wasmtime.Store(engine)
        store.set_epoch_deadline(1)
        store.set_limits(memory_size=memory_mb * 1024 * 1024)

        stop = threading.Event()
        timed_out = threading.Event()
        oversized = threading.Event()

        def _ticker() -> None:
            deadline = time.monotonic() + timeout
            while not stop.is_set():
                if time.monotonic() >= deadline:
                    timed_out.set()
                    engine.increment_epoch()
                    return
                # The guest writes straight to host files, so cap them while it runs.
                if any(path.exists() and path.stat().st_size > max_output for path in (stdout_path, stderr_path)):
                    oversized.set()
                    engine.increment_epoch()
                    return
                time.sleep(0.05)

        module = wasmtime.Module.from_file(engine, str(module_path))
        # Started after compilation so the timeout covers guest execution only.
        ticker = threading.Thread(target=_ticker, daemon=True)

        with tempfile.TemporaryDirectory(prefix="ocmo-sandbox-") as tmp:
            stdin_path, stdout_path, stderr_path = (Path(tmp) / name for name in ("stdin", "stdout", "stderr"))
            stdin_path.write_text(json.dumps({"body": body, "config": config, "context": context}), encoding="utf-8")

            wasi = wasmtime.WasiConfig()
            wasi.argv = ["python.wasm", "/guest/entry.py"]
            wasi.stdin_file = str(stdin_path)
            wasi.stdout_file = str(stdout_path)
            wasi.stderr_file = str(stderr_path)
            wasi.preopen_dir(str(lib_dir), "/usr/local/lib/python3.15", fs_mutable=False)
            wasi.preopen_dir(str(guest_entry.parent), "/guest", fs_mutable=False)

            ticker.start()
            try:
                store.set_wasi(wasi)
                linker = wasmtime.Linker(engine)
                linker.define_wasi()
                instance = linker.instantiate(store, module)
                exports: Any = instance.exports(store)
                start = exports.get("_start")
                if start is not None:
                    start(store)
                else:
                    main = exports.get("main")
                    if main is not None:
                        main(store)
            except Exception as exc:
                msg = str(exc)
                if oversized.is_set():
                    raise SandboxLimitExceeded(f"Sandbox output exceeded {max_output} bytes") from exc
                if timed_out.is_set() and ("trap" in msg.lower() or "interrupted" in msg.lower()):
                    raise SandboxTimeout(f"Sandbox exceeded {timeout}s") from exc
                if "out of memory" in msg.lower() or "limit" in msg.lower():
                    raise SandboxLimitExceeded("Sandbox memory limit exceeded") from exc
                raise SandboxError(msg + self._stderr_tail(stderr_path)) from exc
            finally:
                stop.set()
                ticker.join()

            if stdout_path.stat().st_size > max_output:
                raise SandboxLimitExceeded(f"Sandbox output exceeded {max_output} bytes")
            raw = stdout_path.read_text(encoding="utf-8", errors="replace").strip()
            if not raw:
                raise SandboxError("Sandbox produced no output" + self._stderr_tail(stderr_path))

        try:
            payload = json.loads(raw.splitlines()[-1])
        except json.JSONDecodeError as exc:
            raise SandboxError(f"Invalid sandbox output: {raw[:200]}") from exc
        if not payload.get("ok"):
            raise SandboxError(payload.get("error", "Transformation failed"))
        result = payload.get("result")
        if not isinstance(result, dict):
            raise SandboxError("transform() must return a dict")
        return result

    @staticmethod
    def _stderr_tail(path: Path) -> str:
        text = path.read_text(encoding="utf-8", errors="replace").strip() if path.exists() else ""
        return f"; guest stderr: {text[-2000:]}" if text else ""
