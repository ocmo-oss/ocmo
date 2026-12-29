from __future__ import annotations

from collections.abc import Mapping
from typing import Any, TypeVar, cast

from attrs import define as _attrs_define

from ..models.transformator_update_payload_type_type_0 import TransformatorUpdatePayloadTypeType0
from ..types import UNSET, Unset

T = TypeVar("T", bound="TransformatorUpdatePayload")


@_attrs_define
class TransformatorUpdatePayload:
    """Body for replacing a transformator's code; omitted fields keep their current value.

    Attributes:
        code (str): Python body of `def transform(config, context):`, without the header. Must `return` the config or
            `raise` an exception.
        type_ (None | TransformatorUpdatePayloadTypeType0 | Unset): New type; omit to keep the current one
        description (None | str | Unset): New description; omit to keep the current one
    """

    code: str
    type_: None | TransformatorUpdatePayloadTypeType0 | Unset = UNSET
    description: None | str | Unset = UNSET

    def to_dict(self) -> dict[str, Any]:
        code = self.code

        type_: None | str | Unset
        if isinstance(self.type_, Unset):
            type_ = UNSET
        elif isinstance(self.type_, TransformatorUpdatePayloadTypeType0):
            type_ = self.type_.value
        else:
            type_ = self.type_

        description: None | str | Unset
        if isinstance(self.description, Unset):
            description = UNSET
        else:
            description = self.description

        field_dict: dict[str, Any] = {}

        field_dict.update(
            {
                "code": code,
            }
        )
        if type_ is not UNSET:
            field_dict["type"] = type_
        if description is not UNSET:
            field_dict["description"] = description

        return field_dict

    @classmethod
    def from_dict(cls: type[T], src_dict: Mapping[str, Any]) -> T:
        d = dict(src_dict)
        code = d.pop("code")

        def _parse_type_(data: object) -> None | TransformatorUpdatePayloadTypeType0 | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            try:
                if not isinstance(data, str):
                    raise TypeError()
                type_type_0 = TransformatorUpdatePayloadTypeType0(data)

                return type_type_0
            except (TypeError, ValueError, AttributeError, KeyError):
                pass
            return cast(None | TransformatorUpdatePayloadTypeType0 | Unset, data)

        type_ = _parse_type_(d.pop("type", UNSET))

        def _parse_description(data: object) -> None | str | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            return cast(None | str | Unset, data)

        description = _parse_description(d.pop("description", UNSET))

        transformator_update_payload = cls(
            code=code,
            type_=type_,
            description=description,
        )

        return transformator_update_payload
