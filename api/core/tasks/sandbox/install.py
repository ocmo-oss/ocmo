"""Download and install CPython WASI runtime assets."""

from __future__ import annotations

import hashlib
import io
import shutil
import urllib.request
import zipfile
from pathlib import Path

from .runner import CPYTHON_WASI_SHA256, CPYTHON_WASI_URL_ASSETS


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
    guest_src = Path(__file__).resolve().parent / "guest" / "entry.py"
    guest_dest = dest / "guest" / "entry.py"
    guest_dest.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(guest_src, guest_dest)
    shutil.rmtree(staging, ignore_errors=True)

    try:
        import wasmtime

        engine = wasmtime.Engine()
        module = wasmtime.Module.from_file(engine, str(target_wasm))
        cwasm = dest / "python.cwasm"
        cwasm.write_bytes(module.serialize())
    except Exception:
        pass

    (dest / "SHA256SUMS").write_text(f"{digest}  bundle.zip\n", encoding="utf-8")
