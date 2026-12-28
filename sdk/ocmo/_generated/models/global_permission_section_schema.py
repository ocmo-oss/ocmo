from __future__ import annotations

from collections.abc import Mapping
from typing import TYPE_CHECKING, Any, TypeVar

from attrs import define as _attrs_define

if TYPE_CHECKING:
    from ..models.global_permission_actor_schema import GlobalPermissionActorSchema


T = TypeVar("T", bound="GlobalPermissionSectionSchema")


@_attrs_define
class GlobalPermissionSectionSchema:
    """
    Attributes:
        actors (list[GlobalPermissionActorSchema]):
    """

    actors: list[GlobalPermissionActorSchema]

    def to_dict(self) -> dict[str, Any]:
        actors = []
        for actors_item_data in self.actors:
            actors_item = actors_item_data.to_dict()
            actors.append(actors_item)

        field_dict: dict[str, Any] = {}

        field_dict.update(
            {
                "actors": actors,
            }
        )

        return field_dict

    @classmethod
    def from_dict(cls: type[T], src_dict: Mapping[str, Any]) -> T:
        from ..models.global_permission_actor_schema import GlobalPermissionActorSchema  # noqa: PLC0415

        d = dict(src_dict)
        actors = []
        _actors = d.pop("actors")
        for actors_item_data in _actors:
            actors_item = GlobalPermissionActorSchema.from_dict(actors_item_data)

            actors.append(actors_item)

        global_permission_section_schema = cls(
            actors=actors,
        )

        return global_permission_section_schema
