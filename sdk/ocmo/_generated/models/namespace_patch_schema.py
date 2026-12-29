from __future__ import annotations

from collections.abc import Mapping
from typing import Any, TypeVar, cast

from attrs import define as _attrs_define
from attrs import field as _attrs_field

from ..types import UNSET, Unset

T = TypeVar("T", bound="NamespacePatchSchema")


@_attrs_define
class NamespacePatchSchema:
    """
    Attributes:
        name (None | str | Unset): New namespace name
        description (None | str | Unset): Updated description. Markdown supported
        permissions_tag (None | str | Unset):
        webhooks_tag (None | str | Unset):
        git_sync_tag (None | str | Unset):
        change_requests_enabled (bool | None | Unset):
        change_requests_required_approvals (int | None | Unset):
        change_requests_auto_reject_on_new_version (bool | None | Unset):
        change_requests_max_open_per_user_per_resource (int | None | Unset):
        change_requests_reset_approvals_on_change (bool | None | Unset):
        transformators_enabled (bool | None | Unset):
    """

    name: None | str | Unset = UNSET
    description: None | str | Unset = UNSET
    permissions_tag: None | str | Unset = UNSET
    webhooks_tag: None | str | Unset = UNSET
    git_sync_tag: None | str | Unset = UNSET
    change_requests_enabled: bool | None | Unset = UNSET
    change_requests_required_approvals: int | None | Unset = UNSET
    change_requests_auto_reject_on_new_version: bool | None | Unset = UNSET
    change_requests_max_open_per_user_per_resource: int | None | Unset = UNSET
    change_requests_reset_approvals_on_change: bool | None | Unset = UNSET
    transformators_enabled: bool | None | Unset = UNSET
    additional_properties: dict[str, Any] = _attrs_field(init=False, factory=dict)

    def to_dict(self) -> dict[str, Any]:
        name: None | str | Unset
        if isinstance(self.name, Unset):
            name = UNSET
        else:
            name = self.name

        description: None | str | Unset
        if isinstance(self.description, Unset):
            description = UNSET
        else:
            description = self.description

        permissions_tag: None | str | Unset
        if isinstance(self.permissions_tag, Unset):
            permissions_tag = UNSET
        else:
            permissions_tag = self.permissions_tag

        webhooks_tag: None | str | Unset
        if isinstance(self.webhooks_tag, Unset):
            webhooks_tag = UNSET
        else:
            webhooks_tag = self.webhooks_tag

        git_sync_tag: None | str | Unset
        if isinstance(self.git_sync_tag, Unset):
            git_sync_tag = UNSET
        else:
            git_sync_tag = self.git_sync_tag

        change_requests_enabled: bool | None | Unset
        if isinstance(self.change_requests_enabled, Unset):
            change_requests_enabled = UNSET
        else:
            change_requests_enabled = self.change_requests_enabled

        change_requests_required_approvals: int | None | Unset
        if isinstance(self.change_requests_required_approvals, Unset):
            change_requests_required_approvals = UNSET
        else:
            change_requests_required_approvals = self.change_requests_required_approvals

        change_requests_auto_reject_on_new_version: bool | None | Unset
        if isinstance(self.change_requests_auto_reject_on_new_version, Unset):
            change_requests_auto_reject_on_new_version = UNSET
        else:
            change_requests_auto_reject_on_new_version = self.change_requests_auto_reject_on_new_version

        change_requests_max_open_per_user_per_resource: int | None | Unset
        if isinstance(self.change_requests_max_open_per_user_per_resource, Unset):
            change_requests_max_open_per_user_per_resource = UNSET
        else:
            change_requests_max_open_per_user_per_resource = self.change_requests_max_open_per_user_per_resource

        change_requests_reset_approvals_on_change: bool | None | Unset
        if isinstance(self.change_requests_reset_approvals_on_change, Unset):
            change_requests_reset_approvals_on_change = UNSET
        else:
            change_requests_reset_approvals_on_change = self.change_requests_reset_approvals_on_change

        transformators_enabled: bool | None | Unset
        if isinstance(self.transformators_enabled, Unset):
            transformators_enabled = UNSET
        else:
            transformators_enabled = self.transformators_enabled

        field_dict: dict[str, Any] = {}
        field_dict.update(self.additional_properties)
        field_dict.update({})
        if name is not UNSET:
            field_dict["name"] = name
        if description is not UNSET:
            field_dict["description"] = description
        if permissions_tag is not UNSET:
            field_dict["permissions_tag"] = permissions_tag
        if webhooks_tag is not UNSET:
            field_dict["webhooks_tag"] = webhooks_tag
        if git_sync_tag is not UNSET:
            field_dict["git_sync_tag"] = git_sync_tag
        if change_requests_enabled is not UNSET:
            field_dict["change_requests_enabled"] = change_requests_enabled
        if change_requests_required_approvals is not UNSET:
            field_dict["change_requests_required_approvals"] = change_requests_required_approvals
        if change_requests_auto_reject_on_new_version is not UNSET:
            field_dict["change_requests_auto_reject_on_new_version"] = change_requests_auto_reject_on_new_version
        if change_requests_max_open_per_user_per_resource is not UNSET:
            field_dict["change_requests_max_open_per_user_per_resource"] = (
                change_requests_max_open_per_user_per_resource
            )
        if change_requests_reset_approvals_on_change is not UNSET:
            field_dict["change_requests_reset_approvals_on_change"] = change_requests_reset_approvals_on_change
        if transformators_enabled is not UNSET:
            field_dict["transformators_enabled"] = transformators_enabled

        return field_dict

    @classmethod
    def from_dict(cls: type[T], src_dict: Mapping[str, Any]) -> T:
        d = dict(src_dict)

        def _parse_name(data: object) -> None | str | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            return cast(None | str | Unset, data)

        name = _parse_name(d.pop("name", UNSET))

        def _parse_description(data: object) -> None | str | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            return cast(None | str | Unset, data)

        description = _parse_description(d.pop("description", UNSET))

        def _parse_permissions_tag(data: object) -> None | str | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            return cast(None | str | Unset, data)

        permissions_tag = _parse_permissions_tag(d.pop("permissions_tag", UNSET))

        def _parse_webhooks_tag(data: object) -> None | str | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            return cast(None | str | Unset, data)

        webhooks_tag = _parse_webhooks_tag(d.pop("webhooks_tag", UNSET))

        def _parse_git_sync_tag(data: object) -> None | str | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            return cast(None | str | Unset, data)

        git_sync_tag = _parse_git_sync_tag(d.pop("git_sync_tag", UNSET))

        def _parse_change_requests_enabled(data: object) -> bool | None | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            return cast(bool | None | Unset, data)

        change_requests_enabled = _parse_change_requests_enabled(d.pop("change_requests_enabled", UNSET))

        def _parse_change_requests_required_approvals(data: object) -> int | None | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            return cast(int | None | Unset, data)

        change_requests_required_approvals = _parse_change_requests_required_approvals(
            d.pop("change_requests_required_approvals", UNSET)
        )

        def _parse_change_requests_auto_reject_on_new_version(data: object) -> bool | None | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            return cast(bool | None | Unset, data)

        change_requests_auto_reject_on_new_version = _parse_change_requests_auto_reject_on_new_version(
            d.pop("change_requests_auto_reject_on_new_version", UNSET)
        )

        def _parse_change_requests_max_open_per_user_per_resource(data: object) -> int | None | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            return cast(int | None | Unset, data)

        change_requests_max_open_per_user_per_resource = _parse_change_requests_max_open_per_user_per_resource(
            d.pop("change_requests_max_open_per_user_per_resource", UNSET)
        )

        def _parse_change_requests_reset_approvals_on_change(data: object) -> bool | None | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            return cast(bool | None | Unset, data)

        change_requests_reset_approvals_on_change = _parse_change_requests_reset_approvals_on_change(
            d.pop("change_requests_reset_approvals_on_change", UNSET)
        )

        def _parse_transformators_enabled(data: object) -> bool | None | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            return cast(bool | None | Unset, data)

        transformators_enabled = _parse_transformators_enabled(d.pop("transformators_enabled", UNSET))

        namespace_patch_schema = cls(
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
        )

        namespace_patch_schema.additional_properties = d
        return namespace_patch_schema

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
