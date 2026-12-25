from __future__ import annotations

from collections.abc import Mapping
from typing import Any, TypeVar, cast

from attrs import define as _attrs_define
from attrs import field as _attrs_field

from ..types import UNSET, Unset

T = TypeVar("T", bound="ResolvedParameterSchema")


@_attrs_define
class ResolvedParameterSchema:
    """One parameter row in the `/~resolve-parameters/` debug response.

    Attributes:
        type_ (str):
        description (str | Unset):  Default: ''.
        selector (None | str | Unset):
        secret_reference (None | str | Unset):
        declared_default (Any | None | Unset):
        raw_value (Any | None | Unset):
        effective_value (Any | None | Unset):
        transformers_applied (list[str] | Unset):
        caller_supplied (bool | None | Unset):
    """

    type_: str
    description: str | Unset = ""
    selector: None | str | Unset = UNSET
    secret_reference: None | str | Unset = UNSET
    declared_default: Any | None | Unset = UNSET
    raw_value: Any | None | Unset = UNSET
    effective_value: Any | None | Unset = UNSET
    transformers_applied: list[str] | Unset = UNSET
    caller_supplied: bool | None | Unset = UNSET
    additional_properties: dict[str, Any] = _attrs_field(init=False, factory=dict)

    def to_dict(self) -> dict[str, Any]:
        type_ = self.type_

        description = self.description

        selector: None | str | Unset
        if isinstance(self.selector, Unset):
            selector = UNSET
        else:
            selector = self.selector

        secret_reference: None | str | Unset
        if isinstance(self.secret_reference, Unset):
            secret_reference = UNSET
        else:
            secret_reference = self.secret_reference

        declared_default: Any | None | Unset
        if isinstance(self.declared_default, Unset):
            declared_default = UNSET
        else:
            declared_default = self.declared_default

        raw_value: Any | None | Unset
        if isinstance(self.raw_value, Unset):
            raw_value = UNSET
        else:
            raw_value = self.raw_value

        effective_value: Any | None | Unset
        if isinstance(self.effective_value, Unset):
            effective_value = UNSET
        else:
            effective_value = self.effective_value

        transformers_applied: list[str] | Unset = UNSET
        if not isinstance(self.transformers_applied, Unset):
            transformers_applied = self.transformers_applied

        caller_supplied: bool | None | Unset
        if isinstance(self.caller_supplied, Unset):
            caller_supplied = UNSET
        else:
            caller_supplied = self.caller_supplied

        field_dict: dict[str, Any] = {}
        field_dict.update(self.additional_properties)
        field_dict.update(
            {
                "type": type_,
            }
        )
        if description is not UNSET:
            field_dict["description"] = description
        if selector is not UNSET:
            field_dict["selector"] = selector
        if secret_reference is not UNSET:
            field_dict["secret_reference"] = secret_reference
        if declared_default is not UNSET:
            field_dict["declared_default"] = declared_default
        if raw_value is not UNSET:
            field_dict["raw_value"] = raw_value
        if effective_value is not UNSET:
            field_dict["effective_value"] = effective_value
        if transformers_applied is not UNSET:
            field_dict["transformers_applied"] = transformers_applied
        if caller_supplied is not UNSET:
            field_dict["caller_supplied"] = caller_supplied

        return field_dict

    @classmethod
    def from_dict(cls: type[T], src_dict: Mapping[str, Any]) -> T:
        d = dict(src_dict)
        type_ = d.pop("type")

        description = d.pop("description", UNSET)

        def _parse_selector(data: object) -> None | str | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            return cast(None | str | Unset, data)

        selector = _parse_selector(d.pop("selector", UNSET))

        def _parse_secret_reference(data: object) -> None | str | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            return cast(None | str | Unset, data)

        secret_reference = _parse_secret_reference(d.pop("secret_reference", UNSET))

        def _parse_declared_default(data: object) -> Any | None | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            return cast(Any | None | Unset, data)

        declared_default = _parse_declared_default(d.pop("declared_default", UNSET))

        def _parse_raw_value(data: object) -> Any | None | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            return cast(Any | None | Unset, data)

        raw_value = _parse_raw_value(d.pop("raw_value", UNSET))

        def _parse_effective_value(data: object) -> Any | None | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            return cast(Any | None | Unset, data)

        effective_value = _parse_effective_value(d.pop("effective_value", UNSET))

        transformers_applied = cast(list[str], d.pop("transformers_applied", UNSET))

        def _parse_caller_supplied(data: object) -> bool | None | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            return cast(bool | None | Unset, data)

        caller_supplied = _parse_caller_supplied(d.pop("caller_supplied", UNSET))

        resolved_parameter_schema = cls(
            type_=type_,
            description=description,
            selector=selector,
            secret_reference=secret_reference,
            declared_default=declared_default,
            raw_value=raw_value,
            effective_value=effective_value,
            transformers_applied=transformers_applied,
            caller_supplied=caller_supplied,
        )

        resolved_parameter_schema.additional_properties = d
        return resolved_parameter_schema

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
