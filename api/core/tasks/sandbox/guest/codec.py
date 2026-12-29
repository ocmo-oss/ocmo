"""Lossless JSON form of the value types a parsed YAML config can hold."""

from __future__ import annotations

import base64
from datetime import date, datetime
from typing import Any

_TAG = "$ocmo"


def encode(value: Any) -> Any:
    if value is None or isinstance(value, bool):
        return value
    if isinstance(value, str):
        return str(value)
    if isinstance(value, int):
        # ruamel loads anchored booleans as an int subclass.
        return bool(value) if type(value).__name__ == "ScalarBoolean" else int(value)
    if isinstance(value, float):
        return float(value)
    if isinstance(value, dict):
        if _TAG not in value and all(isinstance(k, str) for k in value):
            return {str(k): encode(v) for k, v in value.items()}
        return {_TAG: "map", "v": [[encode(k), encode(v)] for k, v in value.items()]}
    if isinstance(value, list):
        return [encode(v) for v in value]
    if isinstance(value, tuple):
        return {_TAG: "tuple", "v": [encode(v) for v in value]}
    if isinstance(value, (set, frozenset)):
        return {_TAG: "set", "v": [encode(v) for v in value]}
    if isinstance(value, (bytes, bytearray)):
        return {_TAG: "bytes", "v": base64.b64encode(bytes(value)).decode("ascii")}
    if isinstance(value, datetime):
        return {_TAG: "datetime", "v": value.isoformat()}
    if isinstance(value, date):
        return {_TAG: "date", "v": value.isoformat()}
    raise TypeError(f"Unsupported value type in config: {type(value).__name__}")


def decode(value: Any) -> Any:
    if isinstance(value, list):
        return [decode(v) for v in value]
    if not isinstance(value, dict):
        return value
    kind = value.get(_TAG)
    if kind is None:
        return {k: decode(v) for k, v in value.items()}
    data = value["v"]
    if kind == "map":
        return {decode(k): decode(v) for k, v in data}
    if kind == "tuple":
        return tuple(decode(v) for v in data)
    if kind == "set":
        return {decode(v) for v in data}
    if kind == "bytes":
        return base64.b64decode(data)
    if kind == "datetime":
        return datetime.fromisoformat(data)
    if kind == "date":
        return date.fromisoformat(data)
    raise ValueError(f"Unknown encoded type {kind!r}")
