from __future__ import annotations

from collections.abc import Mapping
from typing import Any, TypeVar

from attrs import define as _attrs_define
from attrs import field as _attrs_field

from ..types import UNSET, Unset

T = TypeVar("T", bound="TaskRetentionSchema")


@_attrs_define
class TaskRetentionSchema:
    """How long job metadata stays in the broker (actual per-job TTLs may differ).

    Attributes:
        default_result_ttl_seconds (int): Successful jobs use this TTL unless the task overrides it
        default_failure_ttl_seconds (int): Failed jobs and canceled metadata retention
        scan_limit_per_registry (int): Newest jobs per queue/state included in list filters and facets
        housekeeping_schedule (str): When expired registry entries are trimmed
        transformator_result_ttl_seconds (int | Unset): TTL for transformator sandbox jobs Default: 7200.
    """

    default_result_ttl_seconds: int
    default_failure_ttl_seconds: int
    scan_limit_per_registry: int
    housekeeping_schedule: str
    transformator_result_ttl_seconds: int | Unset = 7200
    additional_properties: dict[str, Any] = _attrs_field(init=False, factory=dict)

    def to_dict(self) -> dict[str, Any]:
        default_result_ttl_seconds = self.default_result_ttl_seconds

        default_failure_ttl_seconds = self.default_failure_ttl_seconds

        scan_limit_per_registry = self.scan_limit_per_registry

        housekeeping_schedule = self.housekeeping_schedule

        transformator_result_ttl_seconds = self.transformator_result_ttl_seconds

        field_dict: dict[str, Any] = {}
        field_dict.update(self.additional_properties)
        field_dict.update(
            {
                "default_result_ttl_seconds": default_result_ttl_seconds,
                "default_failure_ttl_seconds": default_failure_ttl_seconds,
                "scan_limit_per_registry": scan_limit_per_registry,
                "housekeeping_schedule": housekeeping_schedule,
            }
        )
        if transformator_result_ttl_seconds is not UNSET:
            field_dict["transformator_result_ttl_seconds"] = transformator_result_ttl_seconds

        return field_dict

    @classmethod
    def from_dict(cls: type[T], src_dict: Mapping[str, Any]) -> T:
        d = dict(src_dict)
        default_result_ttl_seconds = d.pop("default_result_ttl_seconds")

        default_failure_ttl_seconds = d.pop("default_failure_ttl_seconds")

        scan_limit_per_registry = d.pop("scan_limit_per_registry")

        housekeeping_schedule = d.pop("housekeeping_schedule")

        transformator_result_ttl_seconds = d.pop("transformator_result_ttl_seconds", UNSET)

        task_retention_schema = cls(
            default_result_ttl_seconds=default_result_ttl_seconds,
            default_failure_ttl_seconds=default_failure_ttl_seconds,
            scan_limit_per_registry=scan_limit_per_registry,
            housekeeping_schedule=housekeeping_schedule,
            transformator_result_ttl_seconds=transformator_result_ttl_seconds,
        )

        task_retention_schema.additional_properties = d
        return task_retention_schema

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
