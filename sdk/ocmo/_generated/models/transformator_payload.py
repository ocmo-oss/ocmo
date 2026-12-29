from __future__ import annotations

from collections.abc import Mapping
from typing import Any, TypeVar

from attrs import define as _attrs_define

from ..models.transformator_payload_type import TransformatorPayloadType
from ..types import UNSET, Unset

T = TypeVar("T", bound="TransformatorPayload")


@_attrs_define
class TransformatorPayload:
    """Body for creating or replacing a transformator.

    Attributes:
        code (str): Python body of `def transform(config, context):`, without the header. Must `return` the config or
            `raise` an exception.
        type_ (TransformatorPayloadType | Unset): `simple` runs only for configs that list it in `_ocmo.transformators`;
            `global` runs on every config resolved in the namespace Default: TransformatorPayloadType.SIMPLE.
        description (str | Unset): What the transformator does Default: ''.
    """

    code: str
    type_: TransformatorPayloadType | Unset = TransformatorPayloadType.SIMPLE
    description: str | Unset = ""

    def to_dict(self) -> dict[str, Any]:
        code = self.code

        type_: str | Unset = UNSET
        if not isinstance(self.type_, Unset):
            type_ = self.type_.value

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

        _type_ = d.pop("type", UNSET)
        type_: TransformatorPayloadType | Unset
        if isinstance(_type_, Unset):
            type_ = UNSET
        else:
            type_ = TransformatorPayloadType(_type_)

        description = d.pop("description", UNSET)

        transformator_payload = cls(
            code=code,
            type_=type_,
            description=description,
        )

        return transformator_payload
