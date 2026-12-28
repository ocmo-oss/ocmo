"""@ocmo_task helpers for core.tests.test_tasks."""

from __future__ import annotations

from core.tasks.registry import ocmo_task


# on_commit=False so tests can wait() inside the TestCase transaction.
@ocmo_task(name="echo_task_test", on_commit=False)
def echo_task(value: str) -> str:
    return value


@ocmo_task(name="bytes_task_test", on_commit=False)
def bytes_task(body: bytes) -> int:
    return len(body)
