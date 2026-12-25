from __future__ import annotations

from collections.abc import Mapping
from typing import Any, TypeVar

from attrs import define as _attrs_define
from attrs import field as _attrs_field

T = TypeVar("T", bound="TaskStatusTotalsSchema")


@_attrs_define
class TaskStatusTotalsSchema:
    """
    Attributes:
        in_queue (int): Queued, scheduled, or deferred
        started (int):
        succeeded (int): Finished successfully
        failed (int): Failed or canceled
    """

    in_queue: int
    started: int
    succeeded: int
    failed: int
    additional_properties: dict[str, Any] = _attrs_field(init=False, factory=dict)

    def to_dict(self) -> dict[str, Any]:
        in_queue = self.in_queue

        started = self.started

        succeeded = self.succeeded

        failed = self.failed

        field_dict: dict[str, Any] = {}
        field_dict.update(self.additional_properties)
        field_dict.update(
            {
                "in_queue": in_queue,
                "started": started,
                "succeeded": succeeded,
                "failed": failed,
            }
        )

        return field_dict

    @classmethod
    def from_dict(cls: type[T], src_dict: Mapping[str, Any]) -> T:
        d = dict(src_dict)
        in_queue = d.pop("in_queue")

        started = d.pop("started")

        succeeded = d.pop("succeeded")

        failed = d.pop("failed")

        task_status_totals_schema = cls(
            in_queue=in_queue,
            started=started,
            succeeded=succeeded,
            failed=failed,
        )

        task_status_totals_schema.additional_properties = d
        return task_status_totals_schema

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
