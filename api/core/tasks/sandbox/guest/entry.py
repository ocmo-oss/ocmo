"""Guest entrypoint executed inside CPython WASI (issue #51)."""

from __future__ import annotations

import json
import sys
from typing import Any


class _GuestFailure(Exception):
    def __init__(self, message: str) -> None:
        self.message = message
        super().__init__(message)


_SAFE_BUILTINS: dict[str, Any] = {
    "True": True,
    "False": False,
    "None": None,
    "abs": abs,
    "all": all,
    "any": any,
    "bool": bool,
    "dict": dict,
    "enumerate": enumerate,
    "float": float,
    "int": int,
    "isinstance": isinstance,
    "len": len,
    "list": list,
    "max": max,
    "min": min,
    "range": range,
    "reversed": reversed,
    "set": set,
    "sorted": sorted,
    "str": str,
    "sum": sum,
    "tuple": tuple,
    "zip": zip,
}


def _fail(message: str) -> None:
    raise _GuestFailure(message)


def _wrap(body: str) -> str:
    indented = "".join(f"    {line}\n" for line in body.splitlines()) or "    pass\n"
    return f"def transform(config, context):\n{indented}"


def main() -> None:
    try:
        payload = json.load(sys.stdin)
        body = payload.get("body")
        config = payload.get("config")
        context = payload.get("context")
        if not isinstance(body, str):
            _fail("Missing body")
        if not isinstance(config, dict):
            _fail("config must be a dict")
        if not isinstance(context, dict):
            _fail("context must be a dict")

        source = _wrap(body)
        compiled = compile(source, "<transformation>", "exec")

        namespace: dict[str, Any] = {"__builtins__": _SAFE_BUILTINS}
        exec(compiled, namespace, namespace)  # noqa: S102
        transform_fn = namespace.get("transform")
        if not callable(transform_fn):
            _fail("transform() not defined")
            raise AssertionError("unreachable")
        result = transform_fn(config, context)
        if not isinstance(result, dict):
            _fail("transform() must return a dict")
        json.dump({"ok": True, "result": result}, sys.stdout)
        sys.stdout.write("\n")
    except _GuestFailure as exc:
        json.dump({"ok": False, "error": exc.message}, sys.stdout)
        sys.stdout.write("\n")
    except SyntaxError as exc:
        json.dump({"ok": False, "error": f"Compile error: {exc}"}, sys.stdout)
        sys.stdout.write("\n")
    except Exception as exc:
        json.dump({"ok": False, "error": str(exc)}, sys.stdout)
        sys.stdout.write("\n")


if __name__ == "__main__":
    main()
