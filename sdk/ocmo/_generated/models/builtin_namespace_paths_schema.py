from __future__ import annotations

from collections.abc import Mapping
from typing import Any, TypeVar, cast

from attrs import define as _attrs_define
from attrs import field as _attrs_field

T = TypeVar("T", bound="BuiltinNamespacePathsSchema")


@_attrs_define
class BuiltinNamespacePathsSchema:
    """
    Attributes:
        config (list[str]): Built-in namespace config paths (e.g. _permissions)
        secret (list[str]): Built-in namespace secret paths
        schema (list[str]): Built-in namespace schema config paths
        order (list[str]): Preferred display order for built-in namespace items in the tree
    """

    config: list[str]
    secret: list[str]
    schema: list[str]
    order: list[str]
    additional_properties: dict[str, Any] = _attrs_field(init=False, factory=dict)

    def to_dict(self) -> dict[str, Any]:
        config = self.config

        secret = self.secret

        schema = self.schema

        order = self.order

        field_dict: dict[str, Any] = {}
        field_dict.update(self.additional_properties)
        field_dict.update(
            {
                "config": config,
                "secret": secret,
                "schema": schema,
                "order": order,
            }
        )

        return field_dict

    @classmethod
    def from_dict(cls: type[T], src_dict: Mapping[str, Any]) -> T:
        d = dict(src_dict)
        config = cast(list[str], d.pop("config"))

        secret = cast(list[str], d.pop("secret"))

        schema = cast(list[str], d.pop("schema"))

        order = cast(list[str], d.pop("order"))

        builtin_namespace_paths_schema = cls(
            config=config,
            secret=secret,
            schema=schema,
            order=order,
        )

        builtin_namespace_paths_schema.additional_properties = d
        return builtin_namespace_paths_schema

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
