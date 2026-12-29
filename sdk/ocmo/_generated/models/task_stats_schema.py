from __future__ import annotations

from collections.abc import Mapping
from typing import TYPE_CHECKING, Any, TypeVar, cast

from attrs import define as _attrs_define
from attrs import field as _attrs_field

if TYPE_CHECKING:
    from ..models.task_retention_schema import TaskRetentionSchema
    from ..models.task_status_totals_schema import TaskStatusTotalsSchema


T = TypeVar("T", bound="TaskStatsSchema")


@_attrs_define
class TaskStatsSchema:
    """
    Attributes:
        totals (TaskStatusTotalsSchema):
        task_types (list[str]):
        namespaces (list[str]):
        retention (TaskRetentionSchema): How long job metadata stays in the broker (actual per-job TTLs may differ).
    """

    totals: TaskStatusTotalsSchema
    task_types: list[str]
    namespaces: list[str]
    retention: TaskRetentionSchema
    additional_properties: dict[str, Any] = _attrs_field(init=False, factory=dict)

    def to_dict(self) -> dict[str, Any]:
        totals = self.totals.to_dict()

        task_types = self.task_types

        namespaces = self.namespaces

        retention = self.retention.to_dict()

        field_dict: dict[str, Any] = {}
        field_dict.update(self.additional_properties)
        field_dict.update(
            {
                "totals": totals,
                "task_types": task_types,
                "namespaces": namespaces,
                "retention": retention,
            }
        )

        return field_dict

    @classmethod
    def from_dict(cls: type[T], src_dict: Mapping[str, Any]) -> T:
        from ..models.task_retention_schema import TaskRetentionSchema  # noqa: PLC0415
        from ..models.task_status_totals_schema import TaskStatusTotalsSchema  # noqa: PLC0415

        d = dict(src_dict)
        totals = TaskStatusTotalsSchema.from_dict(d.pop("totals"))

        task_types = cast(list[str], d.pop("task_types"))

        namespaces = cast(list[str], d.pop("namespaces"))

        retention = TaskRetentionSchema.from_dict(d.pop("retention"))

        task_stats_schema = cls(
            totals=totals,
            task_types=task_types,
            namespaces=namespaces,
            retention=retention,
        )

        task_stats_schema.additional_properties = d
        return task_stats_schema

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
