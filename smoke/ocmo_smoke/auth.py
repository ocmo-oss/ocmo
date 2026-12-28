"""Obtain a Bearer token for smoke tests against the local Dex dev stack."""

from __future__ import annotations

import os

import requests


def resolve_smoke_bearer_token() -> str | None:
    """Return ``OCMO_SMOKE_TOKEN`` or acquire one via the Dex password grant."""

    explicit = os.environ.get("OCMO_SMOKE_TOKEN", "").strip()
    if explicit:
        return explicit

    if os.environ.get("OCMO_SMOKE_SKIP_AUTO_TOKEN", "").lower() in ("1", "true", "yes"):
        return None

    token_url = os.environ.get("OCMO_SMOKE_TOKEN_URL", "http://localhost:8080/dex/token")
    try:
        resp = requests.post(
            token_url,
            data={
                "grant_type": "password",
                "client_id": os.environ.get("OCMO_SMOKE_CLIENT_ID", "ocmo-sdk"),
                "client_secret": os.environ.get(
                    "OCMO_SMOKE_CLIENT_SECRET", "dev-only-ocmo-sdk-secret"
                ),
                "username": os.environ.get("OCMO_SMOKE_USERNAME", "admin@example.com"),
                "password": os.environ.get("OCMO_SMOKE_PASSWORD", "password"),
                "scope": os.environ.get(
                    "OCMO_SMOKE_SCOPES", "openid profile email groups"
                ),
            },
            timeout=15,
        )
    except requests.RequestException:
        return None
    if resp.status_code != 200:
        return None
    data = resp.json()
    token = data.get("access_token")
    return str(token) if token else None