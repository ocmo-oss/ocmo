"""Transformator commands: ``-f`` is raw Python and ``--type`` reaches the SDK."""

from __future__ import annotations

from pathlib import Path
from unittest.mock import MagicMock

import pytest
from click.testing import CliRunner

from ocmo_cli._exit import USAGE_ERROR
from ocmo_cli._sdk_dispatch import unwrap_list_payload
from ocmo_cli.commands.generated import build_action_group

# Valid YAML as well as Python: it must not be parsed as a document.
_CODE = "# comment\nif config.get('a'):\n    config['b'] = {'c': 1}\nreturn config\n"


def _run(action: str, args: list[str]) -> tuple[MagicMock, object]:
    ctx = MagicMock()
    ctx.output = None
    ctx.no_color = True
    ctx.dry_run = False
    ctx.yes = False
    view = ctx.namespace_view.return_value
    for name in ("create_transformator", "replace_transformator", "delete_transformator"):
        getattr(view, name).return_value = None
    result = CliRunner().invoke(build_action_group(action), ["transformator", *args, "-n", "prod"], obj=ctx)
    return view, result


@pytest.fixture
def source(tmp_path: Path) -> str:
    path = tmp_path / "fix.py"
    path.write_text(_CODE)
    return str(path)


def test_create_sends_source_and_type(source: str) -> None:
    view, result = _run("create", ["fix", "--type", "global", "-f", source])
    assert result.exit_code == 0, result.output
    view.create_transformator.assert_called_once_with(name="fix", body={"code": _CODE, "type_": "global"})


def test_update_sends_only_given_fields(source: str) -> None:
    view, result = _run("update", ["fix", "-f", source])
    assert result.exit_code == 0, result.output
    view.replace_transformator.assert_called_once_with(name="fix", body={"code": _CODE})


@pytest.mark.parametrize("action", ["create", "update"])
def test_file_is_required(action: str) -> None:
    view, result = _run(action, ["fix"])
    assert result.exit_code == USAGE_ERROR
    assert not view.create_transformator.called and not view.replace_transformator.called


def test_delete_by_name() -> None:
    view, result = _run("delete", ["fix", "--yes"])
    assert result.exit_code == 0, result.output
    view.delete_transformator.assert_called_once_with(name="fix")


def test_list_rows_are_unwrapped() -> None:
    assert unwrap_list_payload({"transformators": [{"name": "fix"}], "count": 1}) == [{"name": "fix"}]
