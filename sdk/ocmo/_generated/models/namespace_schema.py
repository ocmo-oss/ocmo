from __future__ import annotations

import datetime
from collections.abc import Mapping
from typing import Any, TypeVar

from attrs import define as _attrs_define
from attrs import field as _attrs_field

T = TypeVar("T", bound="NamespaceSchema")


@_attrs_define
class NamespaceSchema:
    """
    Attributes:
        name (str):
        description (str):
        permissions_tag (str):
        webhooks_tag (str):
        git_sync_tag (str):
        change_requests_enabled (bool):
        change_requests_required_approvals (int):
        change_requests_auto_reject_on_new_version (bool):
        change_requests_max_open_per_user_per_resource (int):
        change_requests_reset_approvals_on_change (bool):
        transformators_enabled (bool):
        created_at (datetime.datetime):
        updated_at (datetime.datetime):
    """

    name: str
    description: str
    permissions_tag: str
    webhooks_tag: str
    git_sync_tag: str
    change_requests_enabled: bool
    change_requests_required_approvals: int
    change_requests_auto_reject_on_new_version: bool
    change_requests_max_open_per_user_per_resource: int
    change_requests_reset_approvals_on_change: bool
    transformators_enabled: bool
    created_at: datetime.datetime
    updated_at: datetime.datetime
    additional_properties: dict[str, Any] = _attrs_field(init=False, factory=dict)

    def to_dict(self) -> dict[str, Any]:
        name = self.name

        description = self.description

        permissions_tag = self.permissions_tag

        webhooks_tag = self.webhooks_tag

        git_sync_tag = self.git_sync_tag

        change_requests_enabled = self.change_requests_enabled

        change_requests_required_approvals = self.change_requests_required_approvals

        change_requests_auto_reject_on_new_version = self.change_requests_auto_reject_on_new_version

        change_requests_max_open_per_user_per_resource = self.change_requests_max_open_per_user_per_resource

        change_requests_reset_approvals_on_change = self.change_requests_reset_approvals_on_change

        transformators_enabled = self.transformators_enabled

        created_at = self.created_at.isoformat()

        updated_at = self.updated_at.isoformat()

        field_dict: dict[str, Any] = {}
        field_dict.update(self.additional_properties)
        field_dict.update(
            {
                "name": name,
                "description": description,
                "permissions_tag": permissions_tag,
                "webhooks_tag": webhooks_tag,
                "git_sync_tag": git_sync_tag,
                "change_requests_enabled": change_requests_enabled,
                "change_requests_required_approvals": change_requests_required_approvals,
                "change_requests_auto_reject_on_new_version": change_requests_auto_reject_on_new_version,
                "change_requests_max_open_per_user_per_resource": change_requests_max_open_per_user_per_resource,
                "change_requests_reset_approvals_on_change": change_requests_reset_approvals_on_change,
                "transformators_enabled": transformators_enabled,
                "created_at": created_at,
                "updated_at": updated_at,
            }
        )

        return field_dict

    @classmethod
    def from_dict(cls: type[T], src_dict: Mapping[str, Any]) -> T:
        d = dict(src_dict)
        name = d.pop("name")

        description = d.pop("description")

        permissions_tag = d.pop("permissions_tag")

        webhooks_tag = d.pop("webhooks_tag")

        git_sync_tag = d.pop("git_sync_tag")

        change_requests_enabled = d.pop("change_requests_enabled")

        change_requests_required_approvals = d.pop("change_requests_required_approvals")

        change_requests_auto_reject_on_new_version = d.pop("change_requests_auto_reject_on_new_version")

        change_requests_max_open_per_user_per_resource = d.pop("change_requests_max_open_per_user_per_resource")

        change_requests_reset_approvals_on_change = d.pop("change_requests_reset_approvals_on_change")

        transformators_enabled = d.pop("transformators_enabled")

        created_at = datetime.datetime.fromisoformat(d.pop("created_at"))

        updated_at = datetime.datetime.fromisoformat(d.pop("updated_at"))

        namespace_schema = cls(
            name=name,
            description=description,
            permissions_tag=permissions_tag,
            webhooks_tag=webhooks_tag,
            git_sync_tag=git_sync_tag,
            change_requests_enabled=change_requests_enabled,
            change_requests_required_approvals=change_requests_required_approvals,
            change_requests_auto_reject_on_new_version=change_requests_auto_reject_on_new_version,
            change_requests_max_open_per_user_per_resource=change_requests_max_open_per_user_per_resource,
            change_requests_reset_approvals_on_change=change_requests_reset_approvals_on_change,
            transformators_enabled=transformators_enabled,
            created_at=created_at,
            updated_at=updated_at,
        )

        namespace_schema.additional_properties = d
        return namespace_schema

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
