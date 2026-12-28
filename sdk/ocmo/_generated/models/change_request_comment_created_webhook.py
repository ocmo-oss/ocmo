from __future__ import annotations

from collections.abc import Mapping
from typing import TYPE_CHECKING, Any, Literal, TypeVar, cast

from attrs import define as _attrs_define
from attrs import field as _attrs_field

from ..types import UNSET, Unset

if TYPE_CHECKING:
    from ..models.change_request_webhook_details import ChangeRequestWebhookDetails
    from ..models.ocmo_webhook_actor import OcmoWebhookActor


T = TypeVar("T", bound="ChangeRequestCommentCreatedWebhook")


@_attrs_define
class ChangeRequestCommentCreatedWebhook:
    """
    Attributes:
        namespace (str):
        actor (OcmoWebhookActor):
        timestamp (str): ISO 8601 UTC.
        details (ChangeRequestWebhookDetails):
        path (None | str | Unset): Affected tree path without a leading slash. ``null`` for ``namespace.updated``.
        version (int | None | Unset): Config/template/secret/resolver version, or change-request number for
            ``change_request.*``.
        tag (None | str | Unset): Tag name for ``*.tagged`` events (set or removed). Omitted when not applicable.
        event (Literal['change_request.comment.created'] | Unset):  Default: 'change_request.comment.created'.
    """

    namespace: str
    actor: OcmoWebhookActor
    timestamp: str
    details: ChangeRequestWebhookDetails
    path: None | str | Unset = UNSET
    version: int | None | Unset = UNSET
    tag: None | str | Unset = UNSET
    event: Literal["change_request.comment.created"] | Unset = "change_request.comment.created"
    additional_properties: dict[str, Any] = _attrs_field(init=False, factory=dict)

    def to_dict(self) -> dict[str, Any]:
        namespace = self.namespace

        actor = self.actor.to_dict()

        timestamp = self.timestamp

        details = self.details.to_dict()

        path: None | str | Unset
        if isinstance(self.path, Unset):
            path = UNSET
        else:
            path = self.path

        version: int | None | Unset
        if isinstance(self.version, Unset):
            version = UNSET
        else:
            version = self.version

        tag: None | str | Unset
        if isinstance(self.tag, Unset):
            tag = UNSET
        else:
            tag = self.tag

        event = self.event

        field_dict: dict[str, Any] = {}
        field_dict.update(self.additional_properties)
        field_dict.update(
            {
                "namespace": namespace,
                "actor": actor,
                "timestamp": timestamp,
                "details": details,
            }
        )
        if path is not UNSET:
            field_dict["path"] = path
        if version is not UNSET:
            field_dict["version"] = version
        if tag is not UNSET:
            field_dict["tag"] = tag
        if event is not UNSET:
            field_dict["event"] = event

        return field_dict

    @classmethod
    def from_dict(cls: type[T], src_dict: Mapping[str, Any]) -> T:
        from ..models.change_request_webhook_details import ChangeRequestWebhookDetails  # noqa: PLC0415
        from ..models.ocmo_webhook_actor import OcmoWebhookActor  # noqa: PLC0415

        d = dict(src_dict)
        namespace = d.pop("namespace")

        actor = OcmoWebhookActor.from_dict(d.pop("actor"))

        timestamp = d.pop("timestamp")

        details = ChangeRequestWebhookDetails.from_dict(d.pop("details"))

        def _parse_path(data: object) -> None | str | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            return cast(None | str | Unset, data)

        path = _parse_path(d.pop("path", UNSET))

        def _parse_version(data: object) -> int | None | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            return cast(int | None | Unset, data)

        version = _parse_version(d.pop("version", UNSET))

        def _parse_tag(data: object) -> None | str | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            return cast(None | str | Unset, data)

        tag = _parse_tag(d.pop("tag", UNSET))

        event = cast(Literal["change_request.comment.created"] | Unset, d.pop("event", UNSET))
        if event != "change_request.comment.created" and not isinstance(event, Unset):
            raise ValueError(f"event must match const 'change_request.comment.created', got '{event}'")

        change_request_comment_created_webhook = cls(
            namespace=namespace,
            actor=actor,
            timestamp=timestamp,
            details=details,
            path=path,
            version=version,
            tag=tag,
            event=event,
        )

        change_request_comment_created_webhook.additional_properties = d
        return change_request_comment_created_webhook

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
