from __future__ import annotations

from collections.abc import Mapping
from typing import TYPE_CHECKING, Any, TypeVar

from attrs import define as _attrs_define
from attrs import field as _attrs_field

if TYPE_CHECKING:
    from ..models.transformator_summary_schema import TransformatorSummarySchema


T = TypeVar("T", bound="TransformatorsListSchema")


@_attrs_define
class TransformatorsListSchema:
    """
    Attributes:
        transformators (list[TransformatorSummarySchema]):
        count (int): Number of transformators the caller can read
    """

    transformators: list[TransformatorSummarySchema]
    count: int
    additional_properties: dict[str, Any] = _attrs_field(init=False, factory=dict)

    def to_dict(self) -> dict[str, Any]:
        transformators = []
        for transformators_item_data in self.transformators:
            transformators_item = transformators_item_data.to_dict()
            transformators.append(transformators_item)

        count = self.count

        field_dict: dict[str, Any] = {}
        field_dict.update(self.additional_properties)
        field_dict.update(
            {
                "transformators": transformators,
                "count": count,
            }
        )

        return field_dict

    @classmethod
    def from_dict(cls: type[T], src_dict: Mapping[str, Any]) -> T:
        from ..models.transformator_summary_schema import TransformatorSummarySchema  # noqa: PLC0415

        d = dict(src_dict)
        transformators = []
        _transformators = d.pop("transformators")
        for transformators_item_data in _transformators:
            transformators_item = TransformatorSummarySchema.from_dict(transformators_item_data)

            transformators.append(transformators_item)

        count = d.pop("count")

        transformators_list_schema = cls(
            transformators=transformators,
            count=count,
        )

        transformators_list_schema.additional_properties = d
        return transformators_list_schema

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
