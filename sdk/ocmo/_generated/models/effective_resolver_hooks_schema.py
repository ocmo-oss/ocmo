from __future__ import annotations

from collections.abc import Mapping
from typing import Any, TypeVar, cast

from attrs import define as _attrs_define
from attrs import field as _attrs_field

from ..types import UNSET, Unset

T = TypeVar("T", bound="EffectiveResolverHooksSchema")


@_attrs_define
class EffectiveResolverHooksSchema:
    """Hook commands from the effective resolver configuration.

    Attributes:
        validate (None | str | Unset):
        validate_all (None | str | Unset):
        post_resolve (None | str | Unset):
        post_resolve_all (None | str | Unset):
    """

    validate: None | str | Unset = UNSET
    validate_all: None | str | Unset = UNSET
    post_resolve: None | str | Unset = UNSET
    post_resolve_all: None | str | Unset = UNSET
    additional_properties: dict[str, Any] = _attrs_field(init=False, factory=dict)

    def to_dict(self) -> dict[str, Any]:
        validate: None | str | Unset
        if isinstance(self.validate, Unset):
            validate = UNSET
        else:
            validate = self.validate

        validate_all: None | str | Unset
        if isinstance(self.validate_all, Unset):
            validate_all = UNSET
        else:
            validate_all = self.validate_all

        post_resolve: None | str | Unset
        if isinstance(self.post_resolve, Unset):
            post_resolve = UNSET
        else:
            post_resolve = self.post_resolve

        post_resolve_all: None | str | Unset
        if isinstance(self.post_resolve_all, Unset):
            post_resolve_all = UNSET
        else:
            post_resolve_all = self.post_resolve_all

        field_dict: dict[str, Any] = {}
        field_dict.update(self.additional_properties)
        field_dict.update({})
        if validate is not UNSET:
            field_dict["validate"] = validate
        if validate_all is not UNSET:
            field_dict["validate_all"] = validate_all
        if post_resolve is not UNSET:
            field_dict["post_resolve"] = post_resolve
        if post_resolve_all is not UNSET:
            field_dict["post_resolve_all"] = post_resolve_all

        return field_dict

    @classmethod
    def from_dict(cls: type[T], src_dict: Mapping[str, Any]) -> T:
        d = dict(src_dict)

        def _parse_validate(data: object) -> None | str | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            return cast(None | str | Unset, data)

        validate = _parse_validate(d.pop("validate", UNSET))

        def _parse_validate_all(data: object) -> None | str | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            return cast(None | str | Unset, data)

        validate_all = _parse_validate_all(d.pop("validate_all", UNSET))

        def _parse_post_resolve(data: object) -> None | str | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            return cast(None | str | Unset, data)

        post_resolve = _parse_post_resolve(d.pop("post_resolve", UNSET))

        def _parse_post_resolve_all(data: object) -> None | str | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            return cast(None | str | Unset, data)

        post_resolve_all = _parse_post_resolve_all(d.pop("post_resolve_all", UNSET))

        effective_resolver_hooks_schema = cls(
            validate=validate,
            validate_all=validate_all,
            post_resolve=post_resolve,
            post_resolve_all=post_resolve_all,
        )

        effective_resolver_hooks_schema.additional_properties = d
        return effective_resolver_hooks_schema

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
