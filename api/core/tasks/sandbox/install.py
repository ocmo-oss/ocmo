"""Download and install CPython WASI runtime assets."""

from __future__ import annotations

import compileall
import hashlib
import io
import py_compile
import shutil
import sys
import urllib.request
import zipfile
from pathlib import Path

from .runner import CPYTHON_WASI_SHA256, CPYTHON_WASI_URL_ASSETS, GUEST_STDLIB_PATH, engine_config


def install_sandbox_runtime(dest: Path) -> None:
    dest.mkdir(parents=True, exist_ok=True)
    with urllib.request.urlopen(CPYTHON_WASI_URL_ASSETS, timeout=120) as resp:
        data = resp.read()
    digest = hashlib.sha256(data).hexdigest()
    if digest != CPYTHON_WASI_SHA256:
        raise RuntimeError(f"WASI bundle checksum mismatch: expected {CPYTHON_WASI_SHA256}, got {digest}")
    staging = dest / "_staging"
    if staging.exists():
        shutil.rmtree(staging)
    staging.mkdir()
    with zipfile.ZipFile(io.BytesIO(data)) as archive:
        archive.extractall(staging)
    wasm_candidates = list(staging.rglob("python.wasm"))
    if not wasm_candidates:
        raise RuntimeError("python.wasm not found in WASI bundle")
    wasm = wasm_candidates[0]
    root = wasm.parent
    target_wasm = dest / "python.wasm"
    target_lib = dest / "lib"
    shutil.copy2(wasm, target_wasm)
    lib_src = root / "lib"
    nested = lib_src / "python3.15"
    if nested.is_dir():
        lib_src = nested
    if lib_src.exists():
        if target_lib.exists():
            shutil.rmtree(target_lib)
        shutil.copytree(lib_src, target_lib)
    shutil.rmtree(staging, ignore_errors=True)
    precompile(dest)

    (dest / "SHA256SUMS").write_text(f"{digest}  bundle.zip\n", encoding="utf-8")


def precompile(dest: Path) -> None:
    """Compile the module and the stdlib once, instead of on every sandbox run."""
    import wasmtime

    engine = wasmtime.Engine(engine_config())
    module = wasmtime.Module.from_file(engine, str(dest / "python.wasm"))
    (dest / "python.cwasm").write_bytes(module.serialize())

    # The guest mounts lib read-only, so it cannot cache bytecode itself. Host bytecode only fits
    # the guest when both run the same minor version.
    if sys.version_info[:2] == (3, 15):
        compileall.compile_dir(
            str(dest / "lib"),
            quiet=2,
            stripdir=str(dest / "lib"),
            prependdir=GUEST_STDLIB_PATH,
            invalidation_mode=py_compile.PycInvalidationMode.UNCHECKED_HASH,
        )
