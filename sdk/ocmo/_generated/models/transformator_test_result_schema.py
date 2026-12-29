from __future__ import annotations

from collections.abc import Mapping
from typing import Any, TypeVar, cast

from attrs import define as _attrs_define
from attrs import field as _attrs_field

from ..types import UNSET, Unset

T = TypeVar("T", bound="TransformatorTestResultSchema")


@_attrs_define
class TransformatorTestResultSchema:
    """Outcome of a test run.

    Attributes:
        ok (bool): Whether the transformator returned a config
        result (None | str | Unset): Returned config as YAML
        error (None | str | Unset): Why it failed
        line (int | None | Unset): Line of the body that failed
        output (str | Unset): What the code printed Default: ''.
        output_truncated (bool | Unset): Output beyond 64 KiB was dropped Default: False.
    """

    ok: bool
    result: None | str | Unset = UNSET
    error: None | str | Unset = UNSET
    line: int | None | Unset = UNSET
    output: str | Unset = ""
    output_truncated: bool | Unset = False
    additional_properties: dict[str, Any] = _attrs_field(init=False, factory=dict)

    def to_dict(self) -> dict[str, Any]:
        ok = self.ok

        result: None | str | Unset
        if isinstance(self.result, Unset):
            result = UNSET
        else:
            result = self.result

        error: None | str | Unset
        if isinstance(self.error, Unset):
            error = UNSET
        else:
            error = self.error

        line: int | None | Unset
        if isinstance(self.line, Unset):
            line = UNSET
        else:
            line = self.line

        output = self.output

        output_truncated = self.output_truncated

        field_dict: dict[str, Any] = {}
        field_dict.update(self.additional_properties)
        field_dict.update(
            {
                "ok": ok,
            }
        )
        if result is not UNSET:
            field_dict["result"] = result
        if error is not UNSET:
            field_dict["error"] = error
        if line is not UNSET:
            field_dict["line"] = line
        if output is not UNSET:
            field_dict["output"] = output
        if output_truncated is not UNSET:
            field_dict["output_truncated"] = output_truncated

        return field_dict

    @classmethod
    def from_dict(cls: type[T], src_dict: Mapping[str, Any]) -> T:
        d = dict(src_dict)
        ok = d.pop("ok")

        def _parse_result(data: object) -> None | str | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            return cast(None | str | Unset, data)

        result = _parse_result(d.pop("result", UNSET))

        def _parse_error(data: object) -> None | str | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            return cast(None | str | Unset, data)

        error = _parse_error(d.pop("error", UNSET))

        def _parse_line(data: object) -> int | None | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            return cast(int | None | Unset, data)

        line = _parse_line(d.pop("line", UNSET))

        output = d.pop("output", UNSET)

        output_truncated = d.pop("output_truncated", UNSET)

        transformator_test_result_schema = cls(
            ok=ok,
            result=result,
            error=error,
            line=line,
            output=output,
            output_truncated=output_truncated,
        )

        transformator_test_result_schema.additional_properties = d
        return transformator_test_result_schema

    @property
    def additional_keys(self) -> list[str]:
        return list(self.additional_properties.keys())

    def __getitem__(self, key: str) -> Any:
        return self.additional_properties[key]

    def __setitem__(self, key: str, value: Any) -> None:
        self.additional_properties[key] = value

    def __delitem__(self, key: str) -> None:
        del self.additional_properties[key]

    def __contains__(self, key: str) -> bool:
        return key in self.additional_properties
