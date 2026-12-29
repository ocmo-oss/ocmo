"""Guest entrypoint executed inside CPython WASI (issue #51).

stdin:  {"functions": [[name, body], ...], "items": [value, ...], "context": value, "capture_output": bool}
stdout: {"ok": true, "items": [...]} or {"ok": false, "function": name, "error": str, "line": int | null}
stderr: what print() wrote, when "capture_output" is set

Every function runs, in order, over every item. Values use ``codec``.
"""

from __future__ import annotations

import builtins
import json
import sys
from types import ModuleType, SimpleNamespace
from typing import Any

import codec  # type: ignore[import-not-found]
import rules  # type: ignore[import-not-found]


class _Failure(Exception):
    def __init__(self, function: str, message: str, line: int | None = None) -> None:
        self.payload = {"ok": False, "function": function, "error": message, "line": line}


def _safe_configparser(module: ModuleType, name: str) -> type:
    def read(self: Any, *args: Any, **kwargs: Any) -> None:
        raise OSError("Reading files is not available")

    return type(name, (getattr(module, name),), {"read": read})


class _Print:
    """``print()`` of transformator code. The real stdout carries the response, so it goes to stderr."""

    def __init__(self) -> None:
        self.capture = False
        self.written = 0

    def __call__(self, *values: Any, sep: str = " ", end: str = "\n", file: Any = None, flush: bool = False) -> None:
        if file is not None:  # an in-memory buffer; user code cannot reach a real stream
            builtins.print(*values, sep=sep, end=end, file=file, flush=flush)
            return
        # One byte over the limit tells the host that output was cut.
        room = rules.MAX_PRINT_BYTES + 1 - self.written
        if not self.capture or room <= 0:
            return
        text = sep.join(str(value) for value in values) + end
        data = text.encode("utf-8", "replace")[:room]
        self.written += len(data)
        sys.stderr.buffer.write(data)
        sys.stderr.buffer.flush()  # keeps the output of a run that is killed later


_print = _Print()


def _proxy(name: str) -> SimpleNamespace:
    """Public functions, classes and constants of an allowed module; never its submodules."""
    module = __import__(name, fromlist=["*"])
    names = getattr(module, "__all__", None) or [n for n in dir(module) if not n.startswith("_")]
    only = rules.ONLY_MEMBERS.get(name)
    hidden = rules.HIDDEN_MEMBERS.get(name, frozenset())
    members = {}
    for member in names:
        if member.startswith("_") or member in hidden or (only is not None and member not in only):
            continue
        value = getattr(module, member)
        if not isinstance(value, ModuleType):
            members[member] = value
    if name == "configparser":
        for parser in ("RawConfigParser", "ConfigParser"):
            members[parser] = _safe_configparser(module, parser)
    if name == "os":
        members["path"] = _proxy("os.path")
    return SimpleNamespace(**members)


def _import(name: str, globals: Any = None, locals: Any = None, fromlist: Any = (), level: int = 0) -> Any:
    # C code (datetime.strptime, ...) imports helpers through the running frame's __import__ and passes a
    # list; the import statement passes a tuple or None, and user code cannot reach this function by name.
    if isinstance(fromlist, list):
        return builtins.__import__(name, globals, locals, fromlist, level)
    if level == 0 and name == "urllib" and fromlist and set(fromlist) <= {"parse"}:
        return SimpleNamespace(parse=_proxy("urllib.parse"))
    if level or name not in rules.ALLOWED_MODULES:
        raise ImportError(f"Import is not allowed: {name}")
    if name == "urllib.parse" and not fromlist:
        return SimpleNamespace(parse=_proxy(name))
    if name == "os.path" and not fromlist:  # ``import os.path`` binds ``os``
        return _proxy("os")
    return _proxy(name)


def _load(name: str, body: str) -> Any:
    problems = rules.check_body(body)
    if problems:
        line, message = problems[0]
        raise _Failure(name, message, line)
    safe = {member: getattr(builtins, member) for member in rules.SAFE_BUILTINS}
    safe["__import__"] = _import
    safe["print"] = _print
    namespace: dict[str, Any] = {"__builtins__": safe}
    exec(rules.build(body, name), namespace)  # noqa: S102
    return namespace["transform"]


def _error_line(exc: BaseException, filename: str) -> int | None:
    line = None
    trace = exc.__traceback__
    while trace is not None:
        if trace.tb_frame.f_code.co_filename == filename:
            line = trace.tb_lineno
        trace = trace.tb_next
    return line


def _run(payload: dict[str, Any]) -> list[Any]:
    functions = [(name, _load(name, body)) for name, body in payload["functions"]]
    results = []
    for item in payload["items"]:
        value = codec.decode(item)
        name = ""
        try:
            for name, function in functions:
                value = function(value, codec.decode(payload["context"]))
                if value is None:
                    raise _Failure(name, "Returned None; return the config or raise an exception")
                codec.encode(value)  # fail on the function that produced an unsupported type
            results.append(codec.encode(value))
        except _Failure:
            raise
        except Exception as exc:
            message = f"{type(exc).__name__}: {exc}" if str(exc) else type(exc).__name__
            raise _Failure(name, message, _error_line(exc, name)) from exc
    return results


def main() -> None:
    payload = json.load(sys.stdin)
    _print.capture = bool(payload.get("capture_output"))
    try:
        response: dict[str, Any] = {"ok": True, "items": _run(payload)}
    except _Failure as failure:
        response = failure.payload
    except Exception as exc:  # compile and decode problems outside any function
        response = {"ok": False, "function": None, "error": f"{type(exc).__name__}: {exc}", "line": None}
    sys.stdout.write(json.dumps(response) + "\n")


if __name__ == "__main__":
    main()
