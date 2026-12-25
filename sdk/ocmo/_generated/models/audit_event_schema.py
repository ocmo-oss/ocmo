from __future__ import annotations

import datetime
from collections.abc import Mapping
from typing import Any, TypeVar, cast
from uuid import UUID

from attrs import define as _attrs_define
from attrs import field as _attrs_field

from ..types import UNSET, Unset

T = TypeVar("T", bound="AuditEventSchema")


@_attrs_define
class AuditEventSchema:
    """
    Attributes:
        id (UUID):
        occurred_at (datetime.datetime):
        auth_id (str):
        auth_type (str):
        http_method (str):
        api_endpoint (str):
        event_kind (str):
        client_ip (None | str | Unset):
        user_agent (None | str | Unset):
        auth_email (None | str | Unset):
        token_number (int | None | Unset):
        namespace (None | str | Unset): Denormalized namespace name
        object_type (None | str | Unset):
        object_id (None | str | Unset):
        object_version (int | None | Unset):
        operation (None | str | Unset):
        subresource_type (None | str | Unset):
        subresource (None | str | Unset):
        permission_ok (bool | None | Unset):
        error (None | str | Unset):
        resolve_type (None | str | Unset):
        from_cache (bool | None | Unset):
        parent_event_id (None | Unset | UUID):
    """

    id: UUID
    occurred_at: datetime.datetime
    auth_id: str
    auth_type: str
    http_method: str
    api_endpoint: str
    event_kind: str
    client_ip: None | str | Unset = UNSET
    user_agent: None | str | Unset = UNSET
    auth_email: None | str | Unset = UNSET
    token_number: int | None | Unset = UNSET
    namespace: None | str | Unset = UNSET
    object_type: None | str | Unset = UNSET
    object_id: None | str | Unset = UNSET
    object_version: int | None | Unset = UNSET
    operation: None | str | Unset = UNSET
    subresource_type: None | str | Unset = UNSET
    subresource: None | str | Unset = UNSET
    permission_ok: bool | None | Unset = UNSET
    error: None | str | Unset = UNSET
    resolve_type: None | str | Unset = UNSET
    from_cache: bool | None | Unset = UNSET
    parent_event_id: None | Unset | UUID = UNSET
    additional_properties: dict[str, Any] = _attrs_field(init=False, factory=dict)

    def to_dict(self) -> dict[str, Any]:
        id = str(self.id)

        occurred_at = self.occurred_at.isoformat()

        auth_id = self.auth_id

        auth_type = self.auth_type

        http_method = self.http_method

        api_endpoint = self.api_endpoint

        event_kind = self.event_kind

        client_ip: None | str | Unset
        if isinstance(self.client_ip, Unset):
            client_ip = UNSET
        else:
            client_ip = self.client_ip

        user_agent: None | str | Unset
        if isinstance(self.user_agent, Unset):
            user_agent = UNSET
        else:
            user_agent = self.user_agent

        auth_email: None | str | Unset
        if isinstance(self.auth_email, Unset):
            auth_email = UNSET
        else:
            auth_email = self.auth_email

        token_number: int | None | Unset
        if isinstance(self.token_number, Unset):
            token_number = UNSET
        else:
            token_number = self.token_number

        namespace: None | str | Unset
        if isinstance(self.namespace, Unset):
            namespace = UNSET
        else:
            namespace = self.namespace

        object_type: None | str | Unset
        if isinstance(self.object_type, Unset):
            object_type = UNSET
        else:
            object_type = self.object_type

        object_id: None | str | Unset
        if isinstance(self.object_id, Unset):
            object_id = UNSET
        else:
            object_id = self.object_id

        object_version: int | None | Unset
        if isinstance(self.object_version, Unset):
            object_version = UNSET
        else:
            object_version = self.object_version

        operation: None | str | Unset
        if isinstance(self.operation, Unset):
            operation = UNSET
        else:
            operation = self.operation

        subresource_type: None | str | Unset
        if isinstance(self.subresource_type, Unset):
            subresource_type = UNSET
        else:
            subresource_type = self.subresource_type

        subresource: None | str | Unset
        if isinstance(self.subresource, Unset):
            subresource = UNSET
        else:
            subresource = self.subresource

        permission_ok: bool | None | Unset
        if isinstance(self.permission_ok, Unset):
            permission_ok = UNSET
        else:
            permission_ok = self.permission_ok

        error: None | str | Unset
        if isinstance(self.error, Unset):
            error = UNSET
        else:
            error = self.error

        resolve_type: None | str | Unset
        if isinstance(self.resolve_type, Unset):
            resolve_type = UNSET
        else:
            resolve_type = self.resolve_type

        from_cache: bool | None | Unset
        if isinstance(self.from_cache, Unset):
            from_cache = UNSET
        else:
            from_cache = self.from_cache

        parent_event_id: None | str | Unset
        if isinstance(self.parent_event_id, Unset):
            parent_event_id = UNSET
        elif isinstance(self.parent_event_id, UUID):
            parent_event_id = str(self.parent_event_id)
        else:
            parent_event_id = self.parent_event_id

        field_dict: dict[str, Any] = {}
        field_dict.update(self.additional_properties)
        field_dict.update(
            {
                "id": id,
                "occurred_at": occurred_at,
                "auth_id": auth_id,
                "auth_type": auth_type,
                "http_method": http_method,
                "api_endpoint": api_endpoint,
                "event_kind": event_kind,
            }
        )
        if client_ip is not UNSET:
            field_dict["client_ip"] = client_ip
        if user_agent is not UNSET:
            field_dict["user_agent"] = user_agent
        if auth_email is not UNSET:
            field_dict["auth_email"] = auth_email
        if token_number is not UNSET:
            field_dict["token_number"] = token_number
        if namespace is not UNSET:
            field_dict["namespace"] = namespace
        if object_type is not UNSET:
            field_dict["object_type"] = object_type
        if object_id is not UNSET:
            field_dict["object_id"] = object_id
        if object_version is not UNSET:
            field_dict["object_version"] = object_version
        if operation is not UNSET:
            field_dict["operation"] = operation
        if subresource_type is not UNSET:
            field_dict["subresource_type"] = subresource_type
        if subresource is not UNSET:
            field_dict["subresource"] = subresource
        if permission_ok is not UNSET:
            field_dict["permission_ok"] = permission_ok
        if error is not UNSET:
            field_dict["error"] = error
        if resolve_type is not UNSET:
            field_dict["resolve_type"] = resolve_type
        if from_cache is not UNSET:
            field_dict["from_cache"] = from_cache
        if parent_event_id is not UNSET:
            field_dict["parent_event_id"] = parent_event_id

        return field_dict

    @classmethod
    def from_dict(cls: type[T], src_dict: Mapping[str, Any]) -> T:
        d = dict(src_dict)
        id = UUID(d.pop("id"))

        occurred_at = datetime.datetime.fromisoformat(d.pop("occurred_at"))

        auth_id = d.pop("auth_id")

        auth_type = d.pop("auth_type")

        http_method = d.pop("http_method")

        api_endpoint = d.pop("api_endpoint")

        event_kind = d.pop("event_kind")

        def _parse_client_ip(data: object) -> None | str | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            return cast(None | str | Unset, data)

        client_ip = _parse_client_ip(d.pop("client_ip", UNSET))

        def _parse_user_agent(data: object) -> None | str | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            return cast(None | str | Unset, data)

        user_agent = _parse_user_agent(d.pop("user_agent", UNSET))

        def _parse_auth_email(data: object) -> None | str | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            return cast(None | str | Unset, data)

        auth_email = _parse_auth_email(d.pop("auth_email", UNSET))

        def _parse_token_number(data: object) -> int | None | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            return cast(int | None | Unset, data)

        token_number = _parse_token_number(d.pop("token_number", UNSET))

        def _parse_namespace(data: object) -> None | str | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            return cast(None | str | Unset, data)

        namespace = _parse_namespace(d.pop("namespace", UNSET))

        def _parse_object_type(data: object) -> None | str | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            return cast(None | str | Unset, data)

        object_type = _parse_object_type(d.pop("object_type", UNSET))

        def _parse_object_id(data: object) -> None | str | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            return cast(None | str | Unset, data)

        object_id = _parse_object_id(d.pop("object_id", UNSET))

        def _parse_object_version(data: object) -> int | None | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            return cast(int | None | Unset, data)

        object_version = _parse_object_version(d.pop("object_version", UNSET))

        def _parse_operation(data: object) -> None | str | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            return cast(None | str | Unset, data)

        operation = _parse_operation(d.pop("operation", UNSET))

        def _parse_subresource_type(data: object) -> None | str | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            return cast(None | str | Unset, data)

        subresource_type = _parse_subresource_type(d.pop("subresource_type", UNSET))

        def _parse_subresource(data: object) -> None | str | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            return cast(None | str | Unset, data)

        subresource = _parse_subresource(d.pop("subresource", UNSET))

        def _parse_permission_ok(data: object) -> bool | None | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            return cast(bool | None | Unset, data)

        permission_ok = _parse_permission_ok(d.pop("permission_ok", UNSET))

        def _parse_error(data: object) -> None | str | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            return cast(None | str | Unset, data)

        error = _parse_error(d.pop("error", UNSET))

        def _parse_resolve_type(data: object) -> None | str | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            return cast(None | str | Unset, data)

        resolve_type = _parse_resolve_type(d.pop("resolve_type", UNSET))

        def _parse_from_cache(data: object) -> bool | None | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            return cast(bool | None | Unset, data)

        from_cache = _parse_from_cache(d.pop("from_cache", UNSET))

        def _parse_parent_event_id(data: object) -> None | Unset | UUID:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            try:
                if not isinstance(data, str):
                    raise TypeError()
                parent_event_id_type_0 = UUID(data)

                return parent_event_id_type_0
            except (TypeError, ValueError, AttributeError, KeyError):
                pass
            return cast(None | Unset | UUID, data)

        parent_event_id = _parse_parent_event_id(d.pop("parent_event_id", UNSET))

        audit_event_schema = cls(
            id=id,
            occurred_at=occurred_at,
            auth_id=auth_id,
            auth_type=auth_type,
            http_method=http_method,
            api_endpoint=api_endpoint,
            event_kind=event_kind,
            client_ip=client_ip,
            user_agent=user_agent,
            auth_email=auth_email,
            token_number=token_number,
            namespace=namespace,
            object_type=object_type,
            object_id=object_id,
            object_version=object_version,
            operation=operation,
            subresource_type=subresource_type,
            subresource=subresource,
            permission_ok=permission_ok,
            error=error,
            resolve_type=resolve_type,
            from_cache=from_cache,
            parent_event_id=parent_event_id,
        )

        audit_event_schema.additional_properties = d
        return audit_event_schema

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
