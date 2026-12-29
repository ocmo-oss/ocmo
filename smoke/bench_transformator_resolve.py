"""Resolve latency: baseline vs O(n) vs O(n²) transformators.

Creates a throwaway namespace, a config with extend/parameters/render/cast, then
times full resolves with a fresh cache key each iteration (``param_bench``).

Usage (API + worker + sandbox required):

    cd smoke && OCMO_API_URL=http://localhost:8000 uv run python bench_transformator_resolve.py

Optional env: ``OCMO_BENCH_ITEMS`` (default 400), ``OCMO_BENCH_RUNS`` (40),
``OCMO_BENCH_WARMUP`` (5), ``KEEP_NAMESPACE=1`` to leave data for inspection.
"""

from __future__ import annotations

import json
import os
import statistics
import sys
import time
import uuid
from dataclasses import dataclass
from typing import Callable

import yaml

from ocmo_smoke.bootstrap import grant_smoke_permissions
from ocmo_smoke.client import OcmoApiClient

_CACHE_HEADER = "X-Ocmo-Resolve-Cache"
_MAIN_PATH = "bench/app/service"

LINEAR_TRANSFORMATOR = """\
items = config["workload"]["items"]
total = 0
for row in items:
    total += len(str(row.get("id", ""))) + len(str(row.get("payload", "")))
config["workload"]["transform_sum"] = total
return config
"""

QUADRATIC_TRANSFORMATOR = """\
items = config["workload"]["items"]
total = 0
for left in items:
    for right in items:
        total += len(str(left.get("id", ""))) + len(str(right.get("payload", "")))
config["workload"]["transform_sum"] = total
return config
"""


@dataclass(frozen=True)
class PhaseResult:
    label: str
    seconds: list[float]
    cache_headers: list[str]

    @property
    def median(self) -> float:
        return statistics.median(self.seconds)

    @property
    def mean(self) -> float:
        return statistics.mean(self.seconds)


def _env_int(name: str, default: int) -> int:
    raw = os.environ.get(name)
    return int(raw) if raw else default


def _items(n: int) -> list[dict]:
    return [{"id": f"svc-{i:04d}", "payload": f"value-{i % 17}-{i * 3}"} for i in range(n)]


def _main_document(n_items: int, *, transformators: list[str] | None = None) -> dict:
    ocmo: dict = {
        "parameters": {
            "env": {
                "type": "dynamic",
                "value": "staging",
                "description": "deployment environment",
            }
        },
        "extend": {"configs": ["bench/shared/base", "bench/shared/overlay"]},
        "render": {"templates": ["bench/tpl/summary.txt"]},
    }
    if transformators:
        ocmo["transformators"] = transformators
    return {
        "_ocmo": ocmo,
        "meta": {"env": "{!env}", "benchmark": "transformator-perf"},
        "workload": {"count": n_items, "items": _items(n_items)},
    }


def _save_transformator(client: OcmoApiClient, namespace: str, name: str, code: str) -> None:
    payload = {"type": "simple", "code": code}
    existing = client.request("GET", f"/api/v1/ns/{namespace}/~transformator/{name}")
    method = "PUT" if existing.status_code == 200 else "POST"
    response = client.request(
        method,
        f"/api/v1/ns/{namespace}/~transformator/{name}",
        data=json.dumps(payload),
        content_type="application/json",
    )
    if response.status_code not in (200, 201):
        raise RuntimeError(f"transformator {name}: {response.status_code} {response.text[:500]}")


def _set_main_config(client: OcmoApiClient, namespace: str, n_items: int, transformators: list[str] | None) -> None:
    body = yaml.safe_dump(_main_document(n_items, transformators=transformators)).encode()
    response = client.update_config(namespace, _MAIN_PATH, body)
    if response.status_code != 200:
        raise RuntimeError(f"update main config: {response.status_code} {response.text[:400]}")


def _seed_namespace(client: OcmoApiClient, namespace: str, *, n_items: int) -> None:
    created = client.create_namespace(namespace, description="transformator resolve benchmark")
    if created.status_code not in (200, 201):
        raise RuntimeError(f"create namespace: {created.status_code} {created.text}")
    grant_smoke_permissions(client, namespace)
    enabled = client.patch_namespace(namespace, {"transformators_enabled": True})
    if enabled.status_code != 200:
        raise RuntimeError(f"enable transformators: {enabled.status_code} {enabled.text}")

    for path, doc in (
        (
            "bench/shared/base",
            {
                "cluster": {"name": "bench-cluster", "region": "eu-west"},
                "defaults": {"replicas": 2, "log_level": "info"},
                "tags": {"team": "platform", "cost_center": "cc-42"},
            },
        ),
        (
            "bench/shared/overlay",
            {
                "defaults": {"replicas": 3},
                "feature_flags": {"new_resolver": True, "extra_metrics": True},
            },
        ),
    ):
        response = client.create_config(namespace, path, yaml.safe_dump(doc).encode())
        if response.status_code not in (200, 201):
            raise RuntimeError(f"create {path}: {response.status_code}")

    template = (
        "# benchmark render\n"
        "summary: workloads={{ workload.count }} env={{ meta.env }}\n"
        "note: generated for render step\n"
    )
    response = client.create_template(namespace, "bench/tpl/summary.txt", template)
    if response.status_code not in (200, 201):
        raise RuntimeError(f"create template: {response.status_code}")

    response = client.create_config(
        namespace, _MAIN_PATH, yaml.safe_dump(_main_document(n_items)).encode()
    )
    if response.status_code not in (200, 201):
        raise RuntimeError(f"create main config: {response.status_code} {response.text[:300]}")


def _resolve_timed(client: OcmoApiClient, namespace: str, bench_id: int) -> tuple[float, str]:
    started = time.perf_counter()
    response = client.resolve(
        namespace,
        _MAIN_PATH,
        {"cast": "yaml", "param_env": "prod", "param_bench": str(bench_id)},
    )
    elapsed = time.perf_counter() - started
    if response.status_code != 200:
        raise RuntimeError(f"resolve: {response.status_code} {response.text[:500]}")
    cache = response.headers.get(_CACHE_HEADER, "?")
    if cache == "hit":
        raise RuntimeError(f"unexpected cache hit on param_bench={bench_id}")
    item = response.body["items"][0]
    client.download_artifact(item["url"])
    return elapsed, cache


def _run_phase(
    client: OcmoApiClient,
    namespace: str,
    label: str,
    runs: int,
    warmup: int,
) -> PhaseResult:
    for i in range(warmup):
        _resolve_timed(client, namespace, -1_000 - i)
    seconds: list[float] = []
    headers: list[str] = []
    for i in range(runs):
        elapsed, cache = _resolve_timed(client, namespace, i)
        seconds.append(elapsed)
        headers.append(cache)
    return PhaseResult(label=label, seconds=seconds, cache_headers=headers)


def _print_phase(result: PhaseResult, baseline: PhaseResult | None) -> None:
    med = result.median
    mean = result.mean
    p95 = statistics.quantiles(result.seconds, n=20)[-1] if len(result.seconds) >= 20 else max(result.seconds)
    line = (
        f"{result.label:22}  median={med * 1000:7.1f} ms  mean={mean * 1000:7.1f} ms  "
        f"p95~={p95 * 1000:7.1f} ms  n={len(result.seconds)}"
    )
    if baseline is not None and baseline.median > 0:
        line += f"  vs baseline: x{med / baseline.median:.2f}"
    print(line)
    caches = {h: result.cache_headers.count(h) for h in set(result.cache_headers)}
    print(f"  cache headers: {caches}")


def run_benchmark(
    client: OcmoApiClient,
    *,
    n_items: int,
    runs: int,
    warmup: int,
    setup: Callable[[OcmoApiClient, str], None] | None = None,
) -> list[PhaseResult]:
    namespace = f"bench-tr-{uuid.uuid4().hex[:10]}"
    if setup:
        setup(client, namespace)
    else:
        _seed_namespace(client, namespace, n_items=n_items)

    results: list[PhaseResult] = []
    try:
        print(f"namespace={namespace}  items={n_items}  runs={runs}  warmup={warmup}")
        print(f"config={_MAIN_PATH}  (extend + parameters + render + cast yaml)")
        print()

        results.append(_run_phase(client, namespace, "baseline (no xf)", runs, warmup))
        _print_phase(results[-1], None)

        _save_transformator(client, namespace, "bench", LINEAR_TRANSFORMATOR)
        _set_main_config(client, namespace, n_items, ["bench"])
        results.append(_run_phase(client, namespace, "O(n) transformator", runs, warmup))
        _print_phase(results[-1], results[0])

        _save_transformator(client, namespace, "bench", QUADRATIC_TRANSFORMATOR)
        results.append(_run_phase(client, namespace, "O(n^2) transformator", runs, warmup))
        _print_phase(results[-1], results[0])
        print()
        return results
    finally:
        if not os.environ.get("KEEP_NAMESPACE"):
            client.delete_namespace(namespace)


def main() -> int:
    base_url = os.environ.get("OCMO_API_URL", "http://localhost:8000")
    n_items = _env_int("OCMO_BENCH_ITEMS", 400)
    runs = _env_int("OCMO_BENCH_RUNS", 40)
    warmup = _env_int("OCMO_BENCH_WARMUP", 5)

    client = OcmoApiClient(base_url, timeout=120.0)
    health = client.request("GET", "/api/health")
    if health.status_code != 200:
        print(f"API unhealthy at {base_url}: {health.status_code}", file=sys.stderr)
        return 1

    try:
        run_benchmark(client, n_items=n_items, runs=runs, warmup=warmup)
    except RuntimeError as exc:
        print(f"benchmark failed: {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())