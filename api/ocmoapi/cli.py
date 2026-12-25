"""Management CLI for the OCMO API service (`ocmo-api` console script)."""

from __future__ import annotations

import json
import os
import sys
from pathlib import Path

import click


def _django_setup() -> None:
    os.environ.setdefault("DJANGO_SETTINGS_MODULE", "ocmoapi.settings")
    import django

    django.setup()


def _gunicorn_argv(bind: str, workers: int, timeout: int) -> list[str]:
    return [
        sys.executable,
        "-m",
        "gunicorn",
        "ocmoapi.wsgi:application",
        "--bind",
        bind,
        "--workers",
        str(workers),
        "--timeout",
        str(timeout),
        "--access-logfile",
        "-",
        "--error-logfile",
        "-",
    ]


@click.group(context_settings={"help_option_names": ["-h", "--help"]})
@click.version_option(package_name="ocmo-api", prog_name="ocmo-api")
def cli() -> None:
    """OCMO API service management."""


@cli.command()
@click.option(
    "--noinput",
    is_flag=True,
    default=False,
    help="Run non-interactively (recommended in containers).",
)
def migrate(noinput: bool) -> None:
    """Apply database migrations."""
    _django_setup()
    from django.core.management import call_command

    call_command("migrate", interactive=not noinput)


@cli.command()
@click.option(
    "--bind",
    default="0.0.0.0:8000",
    show_default=True,
    envvar="GUNICORN_BIND",
    help="Bind address (HOST:PORT).",
)
@click.option(
    "--workers",
    default=None,
    type=int,
    envvar="GUNICORN_WORKERS",
    help="Number of worker processes.",
)
@click.option(
    "--timeout",
    default=None,
    type=int,
    envvar="GUNICORN_TIMEOUT",
    help="Worker timeout in seconds.",
)
def serve(bind: str, workers: int | None, timeout: int | None) -> None:
    """Start the production WSGI server (gunicorn)."""
    worker_count = workers if workers is not None else int(os.environ.get("GUNICORN_WORKERS", "4"))
    worker_timeout = timeout if timeout is not None else int(os.environ.get("GUNICORN_TIMEOUT", "120"))
    argv = _gunicorn_argv(bind, worker_count, worker_timeout)
    os.execvp(argv[0], argv)


@cli.command("worker")
@click.option("--queue", "queues", multiple=True, default=["default", "sandbox"], show_default=True)
@click.option("--burst", is_flag=True, default=False, help="Exit when queues are empty.")
@click.option(
    "--with-cron/--no-cron",
    default=True,
    help="Run the task cron scheduler in this process (default: on).",
)
def worker_cmd(queues: tuple[str, ...], burst: bool, with_cron: bool) -> None:
    """Run an RQ worker (and by default the task cron loop) against Valkey / Redis."""
    _django_setup()
    import core.tasks  # noqa: F401 — register @ocmo_task allowlist in this process

    from core.tasks.broker import OcmoWorker, ensure_queue, get_redis_connection, tasks_run_sync
    from core.tasks.serializer import EncryptedJSONSerializer

    if tasks_run_sync():
        raise click.ClickException("Workers cannot run with TESTING=1 (use a real deployment)")
    rq_queues = [ensure_queue(name) for name in queues]
    conn = get_redis_connection()
    worker = OcmoWorker(
        rq_queues,
        connection=conn,
        name=f"ocmo-{os.getpid()}",
        serializer=EncryptedJSONSerializer,
    )
    if with_cron:
        import threading

        from core.tasks.cron import run_cron_loop

        threading.Thread(target=run_cron_loop, daemon=True, name="ocmo-cron").start()
    worker.work(burst=burst)


@cli.command("cron")
def cron_cmd() -> None:
    """Run the OCMO task cron loop."""
    _django_setup()
    from core.tasks.cron import run_cron_loop

    run_cron_loop()


@cli.group("tasks")
def tasks_group() -> None:
    """Inspect and control background tasks (requires Valkey / Redis)."""


@tasks_group.command("list")
@click.option("--queue")
@click.option("--status")
@click.option("--limit", default=50, show_default=True)
def tasks_list(queue: str | None, status: str | None, limit: int) -> None:
    _django_setup()
    from core.managers.tasks import TaskManager

    items = TaskManager().list(queue=queue, status=status, limit=limit)
    for item in items:
        click.echo(
            f"{item.id}\t{item.status}\t{item.queue}\t{item.name}\t"
            f"{item.enqueued_at or ''}\t{item.error_summary or ''}"
        )


@tasks_group.command("show")
@click.argument("task_id")
def tasks_show(task_id: str) -> None:
    _django_setup()
    from core.managers.tasks import TaskManager

    info = TaskManager().get(task_id)
    click.echo(json.dumps(info.__dict__, default=str, indent=2))


@tasks_group.command("cancel")
@click.argument("task_id")
def tasks_cancel(task_id: str) -> None:
    _django_setup()
    from core.managers.tasks import TaskManager

    TaskManager().cancel(task_id)
    click.echo(f"Canceled {task_id}")


@tasks_group.command("requeue")
@click.argument("task_id")
def tasks_requeue(task_id: str) -> None:
    _django_setup()
    from core.managers.tasks import TaskManager

    info = TaskManager().requeue(task_id)
    click.echo(f"Requeued {info.id} ({info.status})")


@tasks_group.command("purge")
@click.option("--status", default="failed", show_default=True)
@click.option("--queue", default="default", show_default=True)
@click.option("--limit", default=100, show_default=True)
def tasks_purge(status: str, queue: str, limit: int) -> None:
    _django_setup()
    from core.managers.tasks import TaskManager

    removed = TaskManager().purge(status=status, queue=queue, limit=limit)
    click.echo(f"Removed {removed} jobs from {status}")


@cli.group("sandbox")
def sandbox_group() -> None:
    """Manage the CPython WASI sandbox runtime."""


@sandbox_group.command("install")
@click.option("--dest", type=click.Path(path_type=Path), default=None)
def sandbox_install(dest: Path | None) -> None:
    _django_setup()
    from django.conf import settings

    from core.tasks.sandbox.install import install_sandbox_runtime

    target = dest or Path(settings.OCMO_SANDBOX_DIR)
    install_sandbox_runtime(target)
    click.echo(f"Installed WASI runtime to {target}")


@sandbox_group.command("run")
@click.option("--body-file", type=click.Path(exists=True, path_type=Path), required=True)
@click.option("--config", default="{}", help="JSON object for config input.")
@click.option("--context", default="{}", help="JSON object for context input.")
def sandbox_run(body_file: Path, config: str, context: str) -> None:
    _django_setup()
    from core.tasks.sandbox.runner import SandboxRunner

    body = body_file.read_text(encoding="utf-8")
    cfg = json.loads(config)
    ctx = json.loads(context)
    if not isinstance(cfg, dict) or not isinstance(ctx, dict):
        raise click.ClickException("--config and --context must be JSON objects")
    result = SandboxRunner().run_transformation(body, cfg, ctx)
    click.echo(json.dumps(result, indent=2))