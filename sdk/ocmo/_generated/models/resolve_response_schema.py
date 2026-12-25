from __future__ import annotations

from collections.abc import Mapping
from typing import TYPE_CHECKING, Any, TypeVar, cast

from attrs import define as _attrs_define
from attrs import field as _attrs_field

from ..types import UNSET, Unset

if TYPE_CHECKING:
    from ..models.effective_resolver_schema import EffectiveResolverSchema
    from ..models.resolve_response_schema_root_type_0 import ResolveResponseSchemaRootType0
    from ..models.resolved_item_schema import ResolvedItemSchema


T = TypeVar("T", bound="ResolveResponseSchema")


@_attrs_define
class ResolveResponseSchema:
    """
    Attributes:
        items (list[ResolvedItemSchema]):
        length (int):
        trace_only (bool | None | Unset):
        root (None | ResolveResponseSchemaRootType0 | Unset):
        resolver (EffectiveResolverSchema | None | Unset):
    """

    items: list[ResolvedItemSchema]
    length: int
    trace_only: bool | None | Unset = UNSET
    root: None | ResolveResponseSchemaRootType0 | Unset = UNSET
    resolver: EffectiveResolverSchema | None | Unset = UNSET
    additional_properties: dict[str, Any] = _attrs_field(init=False, factory=dict)

    def to_dict(self) -> dict[str, Any]:
        from ..models.effective_resolver_schema import EffectiveResolverSchema  # noqa: PLC0415
        from ..models.resolve_response_schema_root_type_0 import ResolveResponseSchemaRootType0  # noqa: PLC0415

        items = []
        for items_item_data in self.items:
            items_item = items_item_data.to_dict()
            items.append(items_item)

        length = self.length

        trace_only: bool | None | Unset
        if isinstance(self.trace_only, Unset):
            trace_only = UNSET
        else:
            trace_only = self.trace_only

        root: dict[str, Any] | None | Unset
        if isinstance(self.root, Unset):
            root = UNSET
        elif isinstance(self.root, ResolveResponseSchemaRootType0):
            root = self.root.to_dict()
        else:
            root = self.root

        resolver: dict[str, Any] | None | Unset
        if isinstance(self.resolver, Unset):
            resolver = UNSET
        elif isinstance(self.resolver, EffectiveResolverSchema):
            resolver = self.resolver.to_dict()
        else:
            resolver = self.resolver

        field_dict: dict[str, Any] = {}
        field_dict.update(self.additional_properties)
        field_dict.update(
            {
                "items": items,
                "length": length,
            }
        )
        if trace_only is not UNSET:
            field_dict["trace_only"] = trace_only
        if root is not UNSET:
            field_dict["root"] = root
        if resolver is not UNSET:
            field_dict["resolver"] = resolver

        return field_dict

    @classmethod
    def from_dict(cls: type[T], src_dict: Mapping[str, Any]) -> T:
        from ..models.effective_resolver_schema import EffectiveResolverSchema  # noqa: PLC0415
        from ..models.resolve_response_schema_root_type_0 import ResolveResponseSchemaRootType0  # noqa: PLC0415
        from ..models.resolved_item_schema import ResolvedItemSchema  # noqa: PLC0415

        d = dict(src_dict)
        items = []
        _items = d.pop("items")
        for items_item_data in _items:
            items_item = ResolvedItemSchema.from_dict(items_item_data)

            items.append(items_item)

        length = d.pop("length")

        def _parse_trace_only(data: object) -> bool | None | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            return cast(bool | None | Unset, data)

        trace_only = _parse_trace_only(d.pop("trace_only", UNSET))

        def _parse_root(data: object) -> None | ResolveResponseSchemaRootType0 | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            try:
                if not isinstance(data, dict):
                    raise TypeError()
                root_type_0 = ResolveResponseSchemaRootType0.from_dict(data)

                return root_type_0
            except (TypeError, ValueError, AttributeError, KeyError):
                pass
            return cast(None | ResolveResponseSchemaRootType0 | Unset, data)

        root = _parse_root(d.pop("root", UNSET))

        def _parse_resolver(data: object) -> EffectiveResolverSchema | None | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            try:
                if not isinstance(data, dict):
                    raise TypeError()
                resolver_type_0 = EffectiveResolverSchema.from_dict(data)

                return resolver_type_0
            except (TypeError, ValueError, AttributeError, KeyError):
                pass
            return cast(EffectiveResolverSchema | None | Unset, data)

        resolver = _parse_resolver(d.pop("resolver", UNSET))

        resolve_response_schema = cls(
            items=items,
            length=length,
            trace_only=trace_only,
            root=root,
            resolver=resolver,
        )

        resolve_response_schema.additional_properties = d
        return resolve_response_schema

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
