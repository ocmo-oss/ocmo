#!/usr/bin/env bash
set -ex

cd /app
uv sync --no-dev
uv run --no-dev python manage.py migrate
uv run --no-dev python manage.py runserver 0.0.0.0:8000