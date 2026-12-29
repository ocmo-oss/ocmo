#!/usr/bin/env bash
set -ex

cd /app
uv sync --no-dev
# Transformators run in the worker and need the CPython WASI runtime.
if [ ! -f "$OCMO_SANDBOX_DIR/python.cwasm" ]; then
    uv run --no-dev ocmo-api sandbox install
fi
exec uv run --no-dev ocmo-api worker