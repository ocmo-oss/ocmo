"""WASI sandbox runner for config transformators."""

from __future__ import annotations

import json
import logging
import tempfile
import threading
import time
from pathlib import Path
from typing import Any

from django.conf import settings

from ...exceptions import SandboxError, SandboxLimitExceeded, SandboxTimeout, SandboxUnavailable
from .guest import codec, rules

logger = logging.getLogger(__name__)

CPYTHON_WASI_RELEASE = "v3.15.2"
CPYTHON_WASI_URL_ASSETS = (
    "https://github.com/brettcannon/cpython-wasi-build/releases/download/"
    f"{CPYTHON_WASI_RELEASE}/python-3.15.2-wasi_sdk-33.zip"
)
# Update together with the URL; matches the digest GitHub publishes for the release asset.
CPYTHON_WASI_SHA256 = "b8a63559c56760bbdc310dedb74fd69d10bcbafae26b705bea0ad353ad256888"
GUEST_STDLIB_PATH = "/usr/local/lib/python3.15"
# Always the packaged copy, so an existing runtime install cannot keep running an outdated guest.
GUEST_DIR = Path(__file__).resolve().parent / "guest"


def engine_config() -> Any:
    """Engine settings shared with the installer: a precompiled module only loads under the same ones."""
    import wasmtime

    config = wasmtime.Config()
    config.epoch_interruption = True
    return config


class SandboxRunner:
    def __init__(self, *, sandbox_dir: str | Path | None = None, guest_dir: str | Path | None = None) -> None:
        if sandbox_dir is not None:
            self.sandbox_dir = Path(sandbox_dir)
        else:
            self.sandbox_dir = Path(str(getattr(settings, "OCMO_SANDBOX_DIR", "/opt/ocmo/wasm")))
        self.guest_dir = Path(guest_dir) if guest_dir is not None else GUEST_DIR

    def _require_runtime(self) -> tuple[Path, Path]:
        wasm = self.sandbox_dir / "python.wasm"
        lib = self.sandbox_dir / "lib"
        if not wasm.exists():
            raise SandboxUnavailable(f"WASI runtime missing under {self.sandbox_dir}; run `ocmo-api sandbox install`")
        if not lib.exists():
            raise SandboxUnavailable(f"WASI lib dir missing at {lib}")
        return wasm, lib

    def _load_module(self, engine: Any, wasm: Path) -> Any:
        import wasmtime

        precompiled = wasm.with_suffix(".cwasm")
        try:
            return wasmtime.Module.deserialize_file(engine, str(precompiled))
        except Exception as exc:
            logger.warning("Compiling %s on every run (%s); re-run `ocmo-api sandbox install`", wasm, exc)
            return wasmtime.Module.from_file(engine, str(wasm))

    def run_transformation(
        self,
        body: str,
        config: Any,
        context: dict[str, Any],
        *,
        timeout: float | None = None,
        memory_mb: int | None = None,
    ) -> Any:
        """Run one function body over one value; raise ``SandboxError`` when it fails."""
        result = self.run_functions(
            [("transform", body)],
            [codec.encode(config)],
            codec.encode(context),
            timeout=timeout,
            memory_mb=memory_mb,
        )
        if not result["ok"]:
            raise SandboxError(result["error"])
        return codec.decode(result["items"][0])

    def run_functions(
        self,
        functions: list[tuple[str, str]],
        items: list[Any],
        context: Any,
        *,
        timeout: float | None = None,
        memory_mb: int | None = None,
        capture_output: bool = False,
    ) -> dict[str, Any]:
        """Run every function, in order, over every item in one guest.

        ``items`` and ``context`` are ``codec``-encoded. Returns the guest response (see ``guest/entry.py``).
        With ``capture_output``, what the code printed is added as ``output`` and ``output_truncated``,
        both to the response and to a raised ``SandboxError``.
        """
        try:
            import wasmtime
        except ImportError as exc:
            raise SandboxUnavailable("wasmtime is not installed") from exc

        module_path, lib_dir = self._require_runtime()
        timeout = timeout if timeout is not None else float(getattr(settings, "OCMO_SANDBOX_TIMEOUT_SECONDS", 10))
        memory_mb = memory_mb if memory_mb is not None else int(getattr(settings, "OCMO_SANDBOX_MEMORY_MB", 128))
        max_output = int(getattr(settings, "OCMO_SANDBOX_MAX_OUTPUT_BYTES", 1024 * 1024)) * max(1, len(items))

        engine = wasmtime.Engine(engine_config())
        store = wasmtime.Store(engine)
        store.set_epoch_deadline(1)
        store.set_limits(memory_size=memory_mb * 1024 * 1024)

        stop = threading.Event()
        timed_out = threading.Event()
        oversized = threading.Event()

        def _ticker() -> None:
            deadline = time.monotonic() + timeout
            while not stop.wait(0.05):
                if time.monotonic() >= deadline:
                    timed_out.set()
                    engine.increment_epoch()
                    return
                # The guest writes straight to host files, so cap them while it runs.
                if any(path.exists() and path.stat().st_size > limit for path, limit in limits()):
                    oversized.set()
                    engine.increment_epoch()
                    return

        def limits() -> tuple[tuple[Path, int], ...]:
            stderr_limit = max_output + (rules.MAX_PRINT_BYTES if capture_output else 0)
            return (stdout_path, max_output), (stderr_path, stderr_limit)

        def printed() -> dict[str, Any]:
            data = stderr_path.read_bytes() if stderr_path.exists() else b""
            return {
                "output": data[: rules.MAX_PRINT_BYTES].decode("utf-8", "replace"),
                "output_truncated": len(data) > rules.MAX_PRINT_BYTES,
            }

        module = self._load_module(engine, module_path)
        # Started after loading so the timeout covers guest execution only.
        ticker = threading.Thread(target=_ticker, daemon=True)

        def tail() -> str:
            # A test run returns stderr as output, so it is not repeated in the error.
            return "" if capture_output else self._stderr_tail(stderr_path)

        with tempfile.TemporaryDirectory(prefix="ocmo-sandbox-") as tmp:
            stdin_path, stdout_path, stderr_path = (Path(tmp) / name for name in ("stdin", "stdout", "stderr"))
            stdin_path.write_text(
                json.dumps(
                    {"functions": functions, "items": items, "context": context, "capture_output": capture_output}
                ),
                encoding="utf-8",
            )

            wasi = wasmtime.WasiConfig()
            wasi.argv = ["python.wasm", "-S", "/guest/entry.py"]
            wasi.stdin_file = str(stdin_path)
            wasi.stdout_file = str(stdout_path)
            wasi.stderr_file = str(stderr_path)
            wasi.preopen_dir(str(lib_dir), GUEST_STDLIB_PATH, fs_mutable=False)
            wasi.preopen_dir(str(self.guest_dir), "/guest", fs_mutable=False)

            try:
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
                    raise SandboxError(msg + tail()) from exc
                finally:
                    stop.set()
                    ticker.join()

                if stdout_path.stat().st_size > max_output:
                    raise SandboxLimitExceeded(f"Sandbox output exceeded {max_output} bytes")
                raw = stdout_path.read_text(encoding="utf-8", errors="replace").strip()
                if not raw:
                    raise SandboxError("Sandbox produced no output" + tail())
                output = printed() if capture_output else {}
            except SandboxError as exc:
                if capture_output:
                    for key, value in printed().items():
                        setattr(exc, key, value)
                raise

        try:
            payload = json.loads(raw.splitlines()[-1])
        except json.JSONDecodeError as exc:
            raise SandboxError(f"Invalid sandbox output: {raw[:200]}") from exc
        if not isinstance(payload, dict) or "ok" not in payload:
            raise SandboxError("Invalid sandbox output")
        return payload | output

    @staticmethod
    def _stderr_tail(path: Path) -> str:
        text = path.read_text(encoding="utf-8", errors="replace").strip() if path.exists() else ""
        return f"; guest stderr: {text[-2000:]}" if text else ""
