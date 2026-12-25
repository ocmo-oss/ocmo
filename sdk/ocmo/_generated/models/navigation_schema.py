from __future__ import annotations

from collections.abc import Mapping
from typing import TYPE_CHECKING, Any, TypeVar, cast

from attrs import define as _attrs_define
from attrs import field as _attrs_field

if TYPE_CHECKING:
    from ..models.tree_navigation_node_schema import TreeNavigationNodeSchema


T = TypeVar("T", bound="NavigationSchema")


@_attrs_define
class NavigationSchema:
    """
    Attributes:
        item (None | TreeNavigationNodeSchema):
        children (list[TreeNavigationNodeSchema]):
        children_count (int): Total number of child nodes (before pagination)
        breadcrumbs (list[str]):
        is_leaf (bool):
    """

    item: None | TreeNavigationNodeSchema
    children: list[TreeNavigationNodeSchema]
    children_count: int
    breadcrumbs: list[str]
    is_leaf: bool
    additional_properties: dict[str, Any] = _attrs_field(init=False, factory=dict)

    def to_dict(self) -> dict[str, Any]:
        from ..models.tree_navigation_node_schema import TreeNavigationNodeSchema  # noqa: PLC0415

        item: dict[str, Any] | None
        if isinstance(self.item, TreeNavigationNodeSchema):
            item = self.item.to_dict()
        else:
            item = self.item

        children = []
        for children_item_data in self.children:
            children_item = children_item_data.to_dict()
            children.append(children_item)

        children_count = self.children_count

        breadcrumbs = self.breadcrumbs

        is_leaf = self.is_leaf

        field_dict: dict[str, Any] = {}
        field_dict.update(self.additional_properties)
        field_dict.update(
            {
                "item": item,
                "children": children,
                "children_count": children_count,
                "breadcrumbs": breadcrumbs,
                "is_leaf": is_leaf,
            }
        )

        return field_dict

    @classmethod
    def from_dict(cls: type[T], src_dict: Mapping[str, Any]) -> T:
        from ..models.tree_navigation_node_schema import TreeNavigationNodeSchema  # noqa: PLC0415

        d = dict(src_dict)

        def _parse_item(data: object) -> None | TreeNavigationNodeSchema:
            if data is None:
                return data
            try:
                if not isinstance(data, dict):
                    raise TypeError()
                item_type_0 = TreeNavigationNodeSchema.from_dict(data)

                return item_type_0
            except (TypeError, ValueError, AttributeError, KeyError):
                pass
            return cast(None | TreeNavigationNodeSchema, data)

        item = _parse_item(d.pop("item"))

        children = []
        _children = d.pop("children")
        for children_item_data in _children:
            children_item = TreeNavigationNodeSchema.from_dict(children_item_data)

            children.append(children_item)

        children_count = d.pop("children_count")

        breadcrumbs = cast(list[str], d.pop("breadcrumbs"))

        is_leaf = d.pop("is_leaf")

        navigation_schema = cls(
            item=item,
            children=children,
            children_count=children_count,
            breadcrumbs=breadcrumbs,
            is_leaf=is_leaf,
        )

        navigation_schema.additional_properties = d
        return navigation_schema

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
