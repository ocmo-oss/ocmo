"""Optional live benchmark (not part of default smoke)."""

from __future__ import annotations

import os

import pytest

from bench_transformator_resolve import run_benchmark
from ocmo_smoke.client import OcmoApiClient

pytestmark = pytest.mark.smoke


@pytest.mark.skipif(os.environ.get("OCMO_BENCHMARK") != "1", reason="set OCMO_BENCHMARK=1 to run")
def test_transformator_resolve_benchmark(api_client: OcmoApiClient) -> None:
    """Sanity-check benchmark completes; timings are printed to stdout."""
    results = run_benchmark(
        api_client,
        n_items=int(os.environ.get("OCMO_BENCH_ITEMS", "200")),
        runs=int(os.environ.get("OCMO_BENCH_RUNS", "12")),
        warmup=2,
    )
    assert len(results) == 3
    for phase in results:
        assert len(phase.seconds) >= 10
        assert phase.median > 0
    assert results[1].median >= results[0].median * 0.8
    assert results[2].median >= results[1].median * 0.8