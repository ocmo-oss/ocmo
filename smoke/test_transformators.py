"""Smoke tests for config transformators (~transformator/ API and resolve).

Needs a worker serving the ``sandbox`` queue with the WASI runtime installed.
"""

from __future__ import annotations

import json
import uuid

import pytest
import yaml

from ocmo_smoke.bootstrap import grant_smoke_permissions
from ocmo_smoke.client import ApiResponse, OcmoApiClient

_CACHE_HEADER = "X-Ocmo-Resolve-Cache"
_UPPER_NAME = 'config["name"] = config["name"].upper()\nreturn config\n'


@pytest.fixture
def namespace(api_client: OcmoApiClient, keep_namespace: bool):
    ns_name = f"smoke-tr-{uuid.uuid4().hex[:8]}"
    created = api_client.create_namespace(ns_name)
    assert created.status_code in (200, 201), created.text
    grant_smoke_permissions(api_client, ns_name)
    enabled = api_client.patch_namespace(ns_name, {"transformators_enabled": True})
    assert enabled.status_code == 200, enabled.text
    yield ns_name
    if not keep_namespace:
        api_client.delete_namespace(ns_name)


def _save(
    client: OcmoApiClient,
    namespace: str,
    name: str,
    code: str,
    *,
    type: str = "simple",
    method: str = "POST",
) -> ApiResponse:
    return client.request(
        method,
        f"/api/v1/ns/{namespace}/~transformator/{name}",
        data=json.dumps({"type": type, "code": code}),
        content_type="application/json",
    )


def _create_config(client: OcmoApiClient, namespace: str, path: str, data: dict):
    created = client.create_config(namespace, path, yaml.safe_dump(data).encode())
    assert created.status_code in (200, 201), created.text


def _resolved(client: OcmoApiClient, namespace: str, path: str):
    response = client.resolve(namespace, path)
    assert response.status_code == 200, response.text
    content = client.download_artifact(response.body["items"][0]["url"])
    return yaml.safe_load(content), response.headers.get(_CACHE_HEADER)


@pytest.mark.smoke
def test_simple_transformator_applies_to_declaring_config(
    api_client: OcmoApiClient, namespace: str
) -> None:
    assert _save(api_client, namespace, "upper", _UPPER_NAME).status_code == 201
    _create_config(
        api_client,
        namespace,
        "app/with",
        {"_ocmo": {"transformators": ["upper"]}, "name": "demo"},
    )
    _create_config(api_client, namespace, "app/without", {"name": "demo"})

    assert _resolved(api_client, namespace, "app/with")[0] == {"name": "DEMO"}
    assert _resolved(api_client, namespace, "app/without")[0] == {"name": "demo"}


@pytest.mark.smoke
def test_extend_source_transformator_runs_before_merge(
    api_client: OcmoApiClient, namespace: str
) -> None:
    assert _save(api_client, namespace, "upper", _UPPER_NAME).status_code == 201
    _create_config(
        api_client,
        namespace,
        "base",
        {"_ocmo": {"transformators": ["upper"]}, "name": "base"},
    )
    _create_config(
        api_client,
        namespace,
        "child",
        {"_ocmo": {"extend": {"configs": ["./base"]}}, "extra": "kept"},
    )

    data, _ = _resolved(api_client, namespace, "child")

    assert data == {"name": "BASE", "extra": "kept"}


@pytest.mark.smoke
def test_global_transformator_invalidates_cached_resolves(
    api_client: OcmoApiClient, namespace: str
) -> None:
    _create_config(api_client, namespace, "app/cfg", {"name": "demo"})
    _resolved(api_client, namespace, "app/cfg")
    before, cache = _resolved(api_client, namespace, "app/cfg")
    assert (before, cache) == ({"name": "demo"}, "hit")

    created = _save(api_client, namespace, "guard", _UPPER_NAME, type="global")
    assert created.status_code == 201, created.text
    assert _resolved(api_client, namespace, "app/cfg") == ({"name": "DEMO"}, "miss")

    replaced = _save(
        api_client,
        namespace,
        "guard",
        'config["name"] += "-v2"\nreturn config\n',
        type="global",
        method="PUT",
    )
    assert replaced.status_code == 200, replaced.text
    assert _resolved(api_client, namespace, "app/cfg") == ({"name": "demo-v2"}, "miss")


@pytest.mark.smoke
def test_raising_transformator_fails_resolve(
    api_client: OcmoApiClient, namespace: str
) -> None:
    code = 'raise ValueError("replicas must be odd")\n'
    assert _save(api_client, namespace, "check", code).status_code == 201
    _create_config(
        api_client,
        namespace,
        "app/cfg",
        {"_ocmo": {"transformators": ["check"]}, "replicas": 2},
    )

    response = api_client.resolve(namespace, "app/cfg")

    assert response.status_code == 422, response.text
    assert "replicas must be odd" in response.text


@pytest.mark.smoke
def test_allowed_import_works(api_client: OcmoApiClient, namespace: str) -> None:
    code = (
        "from urllib.parse import urlencode\n"
        'config["query"] = urlencode(config["params"])\n'
        "return config\n"
    )
    assert _save(api_client, namespace, "query", code).status_code == 201
    _create_config(
        api_client,
        namespace,
        "app/cfg",
        {"_ocmo": {"transformators": ["query"]}, "params": {"q": "a b"}},
    )

    assert _resolved(api_client, namespace, "app/cfg")[0]["query"] == "q=a+b"


@pytest.mark.smoke
def test_dry_run_returns_result_and_output(
    api_client: OcmoApiClient, namespace: str
) -> None:
    code = (
        "import os.path\n"
        'print("got", config["name"])\n'
        'config["file"] = os.path.join("apps", config["name"])\n'
        "return config\n"
    )

    response = api_client.request(
        "POST",
        f"/api/v1/ns/{namespace}/~transformator/draft/~test/",
        data=json.dumps({"code": code, "config": "name: api\n"}),
        content_type="application/json",
    )

    assert response.status_code == 200, response.text
    assert response.body["ok"], response.body
    assert yaml.safe_load(response.body["result"]) == {
        "name": "api",
        "file": "apps/api",
    }
    assert response.body["output"] == "got api\n"


@pytest.mark.smoke
def test_unsafe_code_is_rejected(api_client: OcmoApiClient, namespace: str) -> None:
    response = _save(api_client, namespace, "bad", "import subprocess\nreturn config\n")

    assert response.status_code == 422, response.text
    assert "Line 1" in response.text


@pytest.mark.smoke
def test_too_many_transformators_is_rejected(
    api_client: OcmoApiClient, namespace: str
) -> None:
    """Assumes the default ``OCMO_MAX_CONFIG_TRANSFORMATORS`` of 3."""

    response = api_client.create_config(
        namespace,
        "app/cfg",
        yaml.safe_dump(
            {"_ocmo": {"transformators": ["a", "b", "c", "d"]}, "x": 1}
        ).encode(),
    )

    assert response.status_code == 422, response.text
