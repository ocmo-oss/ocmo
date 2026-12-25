from __future__ import annotations

from collections.abc import Mapping
from typing import TYPE_CHECKING, Any, TypeVar

from attrs import define as _attrs_define
from attrs import field as _attrs_field

from ..types import UNSET, Unset

if TYPE_CHECKING:
    from ..models.effective_resolver_hooks_schema import EffectiveResolverHooksSchema
    from ..models.effective_resolver_schema_parameters_type_0 import EffectiveResolverSchemaParametersType0


T = TypeVar("T", bound="EffectiveResolverSchema")


@_attrs_define
class EffectiveResolverSchema:
    """Effective resolver configuration for a resolver-authenticated resolve call.

    Attributes:
        cast (None | str | Unset):
        parameters (EffectiveResolverSchemaParametersType0 | None | Unset):
        hooks (EffectiveResolverHooksSchema | None | Unset):
    """

    cast: None | str | Unset = UNSET
    parameters: EffectiveResolverSchemaParametersType0 | None | Unset = UNSET
    hooks: EffectiveResolverHooksSchema | None | Unset = UNSET
    additional_properties: dict[str, Any] = _attrs_field(init=False, factory=dict)

    def to_dict(self) -> dict[str, Any]:
        from ..models.effective_resolver_hooks_schema import EffectiveResolverHooksSchema  # noqa: PLC0415
        from ..models.effective_resolver_schema_parameters_type_0 import (
            EffectiveResolverSchemaParametersType0,  # noqa: PLC0415
        )

        cast: None | str | Unset
        if isinstance(self.cast, Unset):
            cast = UNSET
        else:
            cast = self.cast

        parameters: dict[str, Any] | None | Unset
        if isinstance(self.parameters, Unset):
            parameters = UNSET
        elif isinstance(self.parameters, EffectiveResolverSchemaParametersType0):
            parameters = self.parameters.to_dict()
        else:
            parameters = self.parameters

        hooks: dict[str, Any] | None | Unset
        if isinstance(self.hooks, Unset):
            hooks = UNSET
        elif isinstance(self.hooks, EffectiveResolverHooksSchema):
            hooks = self.hooks.to_dict()
        else:
            hooks = self.hooks

        field_dict: dict[str, Any] = {}
        field_dict.update(self.additional_properties)
        field_dict.update({})
        if cast is not UNSET:
            field_dict["cast"] = cast
        if parameters is not UNSET:
            field_dict["parameters"] = parameters
        if hooks is not UNSET:
            field_dict["hooks"] = hooks

        return field_dict

    @classmethod
    def from_dict(cls: type[T], src_dict: Mapping[str, Any]) -> T:
        from ..models.effective_resolver_hooks_schema import EffectiveResolverHooksSchema  # noqa: PLC0415
        from ..models.effective_resolver_schema_parameters_type_0 import (
            EffectiveResolverSchemaParametersType0,  # noqa: PLC0415
        )

        d = dict(src_dict)

        def _parse_cast(data: object) -> None | str | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            return cast(None | str | Unset, data)

        cast = _parse_cast(d.pop("cast", UNSET))

        def _parse_parameters(data: object) -> EffectiveResolverSchemaParametersType0 | None | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            try:
                if not isinstance(data, dict):
                    raise TypeError()
                parameters_type_0 = EffectiveResolverSchemaParametersType0.from_dict(data)

                return parameters_type_0
            except (TypeError, ValueError, AttributeError, KeyError):
                pass
            return cast(EffectiveResolverSchemaParametersType0 | None | Unset, data)

        parameters = _parse_parameters(d.pop("parameters", UNSET))

        def _parse_hooks(data: object) -> EffectiveResolverHooksSchema | None | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            try:
                if not isinstance(data, dict):
                    raise TypeError()
                hooks_type_0 = EffectiveResolverHooksSchema.from_dict(data)

                return hooks_type_0
            except (TypeError, ValueError, AttributeError, KeyError):
                pass
            return cast(EffectiveResolverHooksSchema | None | Unset, data)

        hooks = _parse_hooks(d.pop("hooks", UNSET))

        effective_resolver_schema = cls(
            cast=cast,
            parameters=parameters,
            hooks=hooks,
        )

        effective_resolver_schema.additional_properties = d
        return effective_resolver_schema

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
