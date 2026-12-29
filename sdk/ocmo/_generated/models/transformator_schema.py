from __future__ import annotations

import datetime
from collections.abc import Mapping
from typing import Any, TypeVar

from attrs import define as _attrs_define
from attrs import field as _attrs_field

from ..models.transformator_schema_type import TransformatorSchemaType
from ..types import UNSET, Unset

T = TypeVar("T", bound="TransformatorSchema")


@_attrs_define
class TransformatorSchema:
    """Transformator with its code.

    Attributes:
        name (str): Name, unique in the namespace
        type_ (TransformatorSchemaType): When the transformator runs
        revision (int): Incremented on every change
        created_at (datetime.datetime):
        updated_at (datetime.datetime):
        code (str): Python body of `def transform(config, context):`
        description (str | Unset): What the transformator does Default: ''.
        updated_by (str | Unset): Identity that last saved it Default: ''.
    """

    name: str
    type_: TransformatorSchemaType
    revision: int
    created_at: datetime.datetime
    updated_at: datetime.datetime
    code: str
    description: str | Unset = ""
    updated_by: str | Unset = ""
    additional_properties: dict[str, Any] = _attrs_field(init=False, factory=dict)

    def to_dict(self) -> dict[str, Any]:
        name = self.name

        type_ = self.type_.value

        revision = self.revision

        created_at = self.created_at.isoformat()

        updated_at = self.updated_at.isoformat()

        code = self.code

        description = self.description

        updated_by = self.updated_by

        field_dict: dict[str, Any] = {}
        field_dict.update(self.additional_properties)
        field_dict.update(
            {
                "name": name,
                "type": type_,
                "revision": revision,
                "created_at": created_at,
                "updated_at": updated_at,
                "code": code,
            }
        )
        if description is not UNSET:
            field_dict["description"] = description
        if updated_by is not UNSET:
            field_dict["updated_by"] = updated_by

        return field_dict

    @classmethod
    def from_dict(cls: type[T], src_dict: Mapping[str, Any]) -> T:
        d = dict(src_dict)
        name = d.pop("name")

        type_ = TransformatorSchemaType(d.pop("type"))

        revision = d.pop("revision")

        created_at = datetime.datetime.fromisoformat(d.pop("created_at"))

        updated_at = datetime.datetime.fromisoformat(d.pop("updated_at"))

        code = d.pop("code")

        description = d.pop("description", UNSET)

        updated_by = d.pop("updated_by", UNSET)

        transformator_schema = cls(
            name=name,
            type_=type_,
            revision=revision,
            created_at=created_at,
            updated_at=updated_at,
            code=code,
            description=description,
            updated_by=updated_by,
        )

        transformator_schema.additional_properties = d
        return transformator_schema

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
