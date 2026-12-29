from __future__ import annotations

import datetime
from collections.abc import Mapping
from typing import Any, TypeVar

from attrs import define as _attrs_define
from attrs import field as _attrs_field

from ..models.transformator_summary_schema_type import TransformatorSummarySchemaType
from ..types import UNSET, Unset

T = TypeVar("T", bound="TransformatorSummarySchema")


@_attrs_define
class TransformatorSummarySchema:
    """Transformator without its code.

    Attributes:
        name (str): Name, unique in the namespace
        type_ (TransformatorSummarySchemaType): When the transformator runs
        revision (int): Incremented on every change
        created_at (datetime.datetime):
        updated_at (datetime.datetime):
        description (str | Unset): What the transformator does Default: ''.
        updated_by (str | Unset): Identity that last saved it Default: ''.
    """

    name: str
    type_: TransformatorSummarySchemaType
    revision: int
    created_at: datetime.datetime
    updated_at: datetime.datetime
    description: str | Unset = ""
    updated_by: str | Unset = ""
    additional_properties: dict[str, Any] = _attrs_field(init=False, factory=dict)

    def to_dict(self) -> dict[str, Any]:
        name = self.name

        type_ = self.type_.value

        revision = self.revision

        created_at = self.created_at.isoformat()

        updated_at = self.updated_at.isoformat()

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

        type_ = TransformatorSummarySchemaType(d.pop("type"))

        revision = d.pop("revision")

        created_at = datetime.datetime.fromisoformat(d.pop("created_at"))

        updated_at = datetime.datetime.fromisoformat(d.pop("updated_at"))

        description = d.pop("description", UNSET)

        updated_by = d.pop("updated_by", UNSET)

        transformator_summary_schema = cls(
            name=name,
            type_=type_,
            revision=revision,
            created_at=created_at,
            updated_at=updated_at,
            description=description,
            updated_by=updated_by,
        )

        transformator_summary_schema.additional_properties = d
        return transformator_summary_schema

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
