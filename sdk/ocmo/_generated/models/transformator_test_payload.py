from __future__ import annotations

from collections.abc import Mapping
from typing import Any, TypeVar

from attrs import define as _attrs_define

from ..types import UNSET, Unset

T = TypeVar("T", bound="TransformatorTestPayload")


@_attrs_define
class TransformatorTestPayload:
    """Unsaved transformator code and the dummy data to run it on.

    Attributes:
        code (str): Python body of `def transform(config, context):`, without the header
        config (str): YAML passed as `config`; a `_ocmo` block is removed, as during a resolve
        context (str | Unset): Optional YAML with `config` (`path`, `version`, `tag`), `parameters` and `metadata`; the
            rest of the context is filled in Default: ''.
    """

    code: str
    config: str
    context: str | Unset = ""

    def to_dict(self) -> dict[str, Any]:
        code = self.code

        config = self.config

        context = self.context

        field_dict: dict[str, Any] = {}

        field_dict.update(
            {
                "code": code,
                "config": config,
            }
        )
        if context is not UNSET:
            field_dict["context"] = context

        return field_dict

    @classmethod
    def from_dict(cls: type[T], src_dict: Mapping[str, Any]) -> T:
        d = dict(src_dict)
        code = d.pop("code")

        config = d.pop("config")

        context = d.pop("context", UNSET)

        transformator_test_payload = cls(
            code=code,
            config=config,
            context=context,
        )

        return transformator_test_payload
