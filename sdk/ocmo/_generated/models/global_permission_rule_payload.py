from __future__ import annotations

from collections.abc import Mapping
from typing import TYPE_CHECKING, Any, TypeVar, cast

from attrs import define as _attrs_define
from attrs import field as _attrs_field

from ..types import UNSET, Unset

if TYPE_CHECKING:
    from ..models.global_permission_section_schema import GlobalPermissionSectionSchema


T = TypeVar("T", bound="GlobalPermissionRulePayload")


@_attrs_define
class GlobalPermissionRulePayload:
    """
    Attributes:
        namespace (str): Namespace name glob pattern
        id (None | str | Unset):
        description (None | str | Unset):
        read (GlobalPermissionSectionSchema | None | Unset):
        write (GlobalPermissionSectionSchema | None | Unset):
        delete (GlobalPermissionSectionSchema | None | Unset):
        audit (GlobalPermissionSectionSchema | None | Unset):
    """

    namespace: str
    id: None | str | Unset = UNSET
    description: None | str | Unset = UNSET
    read: GlobalPermissionSectionSchema | None | Unset = UNSET
    write: GlobalPermissionSectionSchema | None | Unset = UNSET
    delete: GlobalPermissionSectionSchema | None | Unset = UNSET
    audit: GlobalPermissionSectionSchema | None | Unset = UNSET
    additional_properties: dict[str, Any] = _attrs_field(init=False, factory=dict)

    def to_dict(self) -> dict[str, Any]:
        from ..models.global_permission_section_schema import GlobalPermissionSectionSchema  # noqa: PLC0415

        namespace = self.namespace

        id: None | str | Unset
        if isinstance(self.id, Unset):
            id = UNSET
        else:
            id = self.id

        description: None | str | Unset
        if isinstance(self.description, Unset):
            description = UNSET
        else:
            description = self.description

        read: dict[str, Any] | None | Unset
        if isinstance(self.read, Unset):
            read = UNSET
        elif isinstance(self.read, GlobalPermissionSectionSchema):
            read = self.read.to_dict()
        else:
            read = self.read

        write: dict[str, Any] | None | Unset
        if isinstance(self.write, Unset):
            write = UNSET
        elif isinstance(self.write, GlobalPermissionSectionSchema):
            write = self.write.to_dict()
        else:
            write = self.write

        delete: dict[str, Any] | None | Unset
        if isinstance(self.delete, Unset):
            delete = UNSET
        elif isinstance(self.delete, GlobalPermissionSectionSchema):
            delete = self.delete.to_dict()
        else:
            delete = self.delete

        audit: dict[str, Any] | None | Unset
        if isinstance(self.audit, Unset):
            audit = UNSET
        elif isinstance(self.audit, GlobalPermissionSectionSchema):
            audit = self.audit.to_dict()
        else:
            audit = self.audit

        field_dict: dict[str, Any] = {}
        field_dict.update(self.additional_properties)
        field_dict.update(
            {
                "namespace": namespace,
            }
        )
        if id is not UNSET:
            field_dict["id"] = id
        if description is not UNSET:
            field_dict["description"] = description
        if read is not UNSET:
            field_dict["read"] = read
        if write is not UNSET:
            field_dict["write"] = write
        if delete is not UNSET:
            field_dict["delete"] = delete
        if audit is not UNSET:
            field_dict["audit"] = audit

        return field_dict

    @classmethod
    def from_dict(cls: type[T], src_dict: Mapping[str, Any]) -> T:
        from ..models.global_permission_section_schema import GlobalPermissionSectionSchema  # noqa: PLC0415

        d = dict(src_dict)
        namespace = d.pop("namespace")

        def _parse_id(data: object) -> None | str | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            return cast(None | str | Unset, data)

        id = _parse_id(d.pop("id", UNSET))

        def _parse_description(data: object) -> None | str | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            return cast(None | str | Unset, data)

        description = _parse_description(d.pop("description", UNSET))

        def _parse_read(data: object) -> GlobalPermissionSectionSchema | None | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            try:
                if not isinstance(data, dict):
                    raise TypeError()
                read_type_0 = GlobalPermissionSectionSchema.from_dict(data)

                return read_type_0
            except (TypeError, ValueError, AttributeError, KeyError):
                pass
            return cast(GlobalPermissionSectionSchema | None | Unset, data)

        read = _parse_read(d.pop("read", UNSET))

        def _parse_write(data: object) -> GlobalPermissionSectionSchema | None | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            try:
                if not isinstance(data, dict):
                    raise TypeError()
                write_type_0 = GlobalPermissionSectionSchema.from_dict(data)

                return write_type_0
            except (TypeError, ValueError, AttributeError, KeyError):
                pass
            return cast(GlobalPermissionSectionSchema | None | Unset, data)

        write = _parse_write(d.pop("write", UNSET))

        def _parse_delete(data: object) -> GlobalPermissionSectionSchema | None | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            try:
                if not isinstance(data, dict):
                    raise TypeError()
                delete_type_0 = GlobalPermissionSectionSchema.from_dict(data)

                return delete_type_0
            except (TypeError, ValueError, AttributeError, KeyError):
                pass
            return cast(GlobalPermissionSectionSchema | None | Unset, data)

        delete = _parse_delete(d.pop("delete", UNSET))

        def _parse_audit(data: object) -> GlobalPermissionSectionSchema | None | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            try:
                if not isinstance(data, dict):
                    raise TypeError()
                audit_type_0 = GlobalPermissionSectionSchema.from_dict(data)

                return audit_type_0
            except (TypeError, ValueError, AttributeError, KeyError):
                pass
            return cast(GlobalPermissionSectionSchema | None | Unset, data)

        audit = _parse_audit(d.pop("audit", UNSET))

        global_permission_rule_payload = cls(
            namespace=namespace,
            id=id,
            description=description,
            read=read,
            write=write,
            delete=delete,
            audit=audit,
        )

        global_permission_rule_payload.additional_properties = d
        return global_permission_rule_payload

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
