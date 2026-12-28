#!/usr/bin/env bash
set -ex

cd /app
uv sync --no-dev
exec uv run --no-dev ocmo-api worker