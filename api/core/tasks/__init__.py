"""OCMO async task facade (RQ)."""

from __future__ import annotations

# Register tasks (import side effect: @ocmo_task allowlist).
from core.managers.webhook import main as _webhook_main  # noqa: F401

from . import jobs_builtin as _jobs_builtin  # noqa: F401
from .jobs_builtin import run_in_sandbox
from .registry import TaskHandle, ocmo_task
from .sandbox import SandboxRunner

__all__ = [
    "TaskHandle",
    "SandboxRunner",
    "ocmo_task",
    "run_in_sandbox",
]
