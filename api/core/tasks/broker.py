"""Valkey/Redis connections, RQ queues, and the fork worker."""

from __future__ import annotations

import threading
from typing import TYPE_CHECKING

from django.conf import settings
from django.db import connections
from redis import Redis
from redis.backoff import NoBackoff
from redis.retry import Retry
from rq import Queue
from rq.worker import SHUTDOWN_SIGNAL, Worker, WorkerStatus

from .allowlist import OcmoJob
from .serializer import EncryptedJSONSerializer

if TYPE_CHECKING:
    import fakeredis

_FAKE_SERVER: fakeredis.FakeServer | None = None
_FAKE_LOCK = threading.Lock()
_QUEUES: dict[str, Queue] = {}


class OcmoWorker(Worker):
    """RQ worker that drops DB connections before running jobs."""

    job_class = OcmoJob

    def execute_job(self, job, queue):  # noqa: ANN001
        """Run ``sandbox`` jobs in this process; fork for everything else.

        A forked job pays the wasmtime import and first-run setup every time, and wasmtime cannot
        be warmed up before forking. The WASM guest is already isolated from the worker.
        """
        if queue.name != "sandbox":
            return super().execute_job(job, queue)
        execution = self.prepare_execution(job)
        self.perform_job(job, queue, execution)
        self.set_state(WorkerStatus.IDLE)

    def kill_horse(self, sig=SHUTDOWN_SIGNAL):  # noqa: ANN001
        """Do not signal the worker process group when a sandbox job runs in-process."""
        if not self.horse_pid:
            self.log.warning("Worker %s: skip kill_horse; no work-horse (in-process job)", self.name)
            return
        return super().kill_horse(sig)

    def perform_job(self, job, queue, execution):  # noqa: ANN001
        connections.close_all()
        return super().perform_job(job, queue, execution)


def tasks_run_sync() -> bool:
    """Run jobs inline (Django unit tests only)."""
    return bool(getattr(settings, "TESTING", False))


def get_redis_connection() -> Redis:
    if tasks_run_sync():
        import fakeredis

        global _FAKE_SERVER
        with _FAKE_LOCK:
            if _FAKE_SERVER is None:
                _FAKE_SERVER = fakeredis.FakeServer()
        return fakeredis.FakeRedis(server=_FAKE_SERVER, decode_responses=False)
    url = getattr(settings, "OCMO_TASKS_REDIS_URL", "redis://localhost:6379/0")
    # Bounded so an unreachable or stalled broker cannot hang API requests; redis-py
    # retries many times by default. The RQ worker raises socket_timeout for blocking reads.
    return Redis.from_url(
        url,
        decode_responses=False,
        socket_connect_timeout=2,
        socket_timeout=5,
        retry=Retry(NoBackoff(), 1),
    )


def get_queue(name: str = "default") -> Queue:
    cached = _QUEUES.get(name)
    if cached is not None:
        return cached
    conn = get_redis_connection()
    queue = Queue(
        name,
        connection=conn,
        is_async=not tasks_run_sync(),
        job_class=OcmoJob,
        serializer=EncryptedJSONSerializer,
        default_timeout=getattr(settings, "OCMO_TASKS_DEFAULT_TIMEOUT", 300),
    )
    _QUEUES[name] = queue
    return queue


def ensure_queue(name: str) -> Queue:
    return get_queue(name)


def reset_for_tests() -> None:
    """Clear cached queues and in-memory Valkey stand-in (tests only)."""
    global _FAKE_SERVER
    _QUEUES.clear()
    with _FAKE_LOCK:
        _FAKE_SERVER = None
