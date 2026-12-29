"""Turn the dummy data of a transformator test into what the sandbox receives.

The pasted YAML can hold secrets, and error messages are kept in the audit log,
so messages name the place of a problem and never quote the input.
"""

from __future__ import annotations

from typing import Any

from django.conf import settings
from pydantic import ValidationError as PydanticValidationError
from ruamel.yaml import YAML
from ruamel.yaml.error import MarkedYAMLError, YAMLError

from ..exceptions import TransformatorInvalid
from ..schemas.requests import ConfigOcmoMetadataSchema, TransformatorTestContextSchema
from ..tasks.sandbox.guest import codec


def build_test_input(namespace: str, config: str, context: str) -> tuple[Any, Any, str]:
    """Return ``(item, context, config_path)``; item and context are ``codec``-encoded like a resolve."""
    data = _load(config, "Config")
    if data is None:
        raise TransformatorInvalid(["Config is empty"])
    ocmo = data.pop("_ocmo", None) if isinstance(data, dict) else None

    given = _validate(TransformatorTestContextSchema, _load(context, "Context") or {}, "Context")
    metadata = given.metadata if given.metadata is not None else ocmo
    if metadata is not None:
        label = "Context metadata" if given.metadata is not None else "_ocmo"
        metadata = _validate(ConfigOcmoMetadataSchema, metadata, label).model_dump(
            mode="json", by_alias=True, exclude_none=True
        )

    run_context = {
        "namespace": namespace,
        "config": {
            "path": given.config.path,
            "name": given.config.path.rstrip("/").rsplit("/", 1)[-1],
            "version": given.config.version,
            "tag": given.config.tag,
        },
        "metadata": metadata or {},
        "parameters": given.parameters,
    }
    try:
        return codec.encode(data), codec.encode(run_context), given.config.path
    except TypeError as exc:
        raise TransformatorInvalid([str(exc)]) from exc


def _load(text: str, label: str) -> Any:
    try:
        # The same YAML version as the resolve pipeline.
        data = YAML(typ="safe", pure=True).load(text)
        too_large = _expanded_size(data, {}) > 4 * settings.OCMO_MAX_CONFIG_UPLOAD_BYTES
    except MarkedYAMLError as exc:
        line = f" (line {exc.problem_mark.line + 1})" if exc.problem_mark else ""
        raise TransformatorInvalid([f"{label} is not valid YAML{line}"]) from None
    except YAMLError, ValueError, RecursionError:
        raise TransformatorInvalid([f"{label} is not valid YAML"]) from None
    if too_large:
        raise TransformatorInvalid([f"{label} is too large once its YAML aliases are expanded"])
    return data


def _expanded_size(value: Any, seen: dict[int, int | None]) -> int:
    """Size with every alias written out; aliases of aliases grow exponentially."""
    if isinstance(value, (str, bytes)):
        return 1 + len(value)
    if not isinstance(value, (dict, list, tuple, set)):
        return 1
    key = id(value)
    if key in seen:
        size = seen[key]
        if size is None:  # a container that holds itself
            raise RecursionError
        return size
    seen[key] = None
    children = [*value.keys(), *value.values()] if isinstance(value, dict) else value
    total = 1 + sum(_expanded_size(child, seen) for child in children)
    seen[key] = total
    return total


def _validate(schema: Any, data: Any, label: str) -> Any:
    try:
        return schema.model_validate(data)
    except PydanticValidationError as exc:
        messages = []
        for error in exc.errors(include_input=False, include_url=False):
            location = ".".join(str(part) for part in error["loc"])
            messages.append(f"{label}{'.' + location if location else ''}: {error['msg']}")
        raise TransformatorInvalid(messages) from None
