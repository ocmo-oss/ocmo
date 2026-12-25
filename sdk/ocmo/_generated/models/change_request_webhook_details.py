from __future__ import annotations

from collections.abc import Mapping
from typing import Any, TypeVar, cast

from attrs import define as _attrs_define
from attrs import field as _attrs_field

from ..models.change_request_webhook_details_reject_kind_type_0 import ChangeRequestWebhookDetailsRejectKindType0
from ..models.change_request_webhook_details_update_kind_type_0 import ChangeRequestWebhookDetailsUpdateKindType0
from ..types import UNSET, Unset

T = TypeVar("T", bound="ChangeRequestWebhookDetails")


@_attrs_define
class ChangeRequestWebhookDetails:
    """
    Attributes:
        node_type (str): ``config``, ``template``, or ``secret``.
        number (int): Change-request number (same as payload ``version``).
        status (None | str | Unset): CR status at event time.
        base_version (int | None | Unset): Item version the CR was opened against.
        title (None | str | Unset):
        update_kind (ChangeRequestWebhookDetailsUpdateKindType0 | None | Unset): Present on ``change_request.updated`` —
            which fields changed.
        reject_kind (ChangeRequestWebhookDetailsRejectKindType0 | None | Unset): Present on ``change_request.rejected``.
        rejected_reason (None | str | Unset): Human or system reason when rejected.
        rejected_by (None | str | Unset): Actor email or ``system``.
        approval_count (int | None | Unset): Approvals recorded after approve/unapprove.
        required_approvals (int | None | Unset): Namespace ``change_requests_required_approvals`` at event time.
        applied_version (int | None | Unset): New item version after apply.
        applied_by (None | str | Unset):
        comment_id (int | None | Unset): New comment id on ``change_request.comment.created``.
        author (None | str | Unset): Comment author email on ``change_request.comment.created``.
    """

    node_type: str
    number: int
    status: None | str | Unset = UNSET
    base_version: int | None | Unset = UNSET
    title: None | str | Unset = UNSET
    update_kind: ChangeRequestWebhookDetailsUpdateKindType0 | None | Unset = UNSET
    reject_kind: ChangeRequestWebhookDetailsRejectKindType0 | None | Unset = UNSET
    rejected_reason: None | str | Unset = UNSET
    rejected_by: None | str | Unset = UNSET
    approval_count: int | None | Unset = UNSET
    required_approvals: int | None | Unset = UNSET
    applied_version: int | None | Unset = UNSET
    applied_by: None | str | Unset = UNSET
    comment_id: int | None | Unset = UNSET
    author: None | str | Unset = UNSET
    additional_properties: dict[str, Any] = _attrs_field(init=False, factory=dict)

    def to_dict(self) -> dict[str, Any]:
        node_type = self.node_type

        number = self.number

        status: None | str | Unset
        if isinstance(self.status, Unset):
            status = UNSET
        else:
            status = self.status

        base_version: int | None | Unset
        if isinstance(self.base_version, Unset):
            base_version = UNSET
        else:
            base_version = self.base_version

        title: None | str | Unset
        if isinstance(self.title, Unset):
            title = UNSET
        else:
            title = self.title

        update_kind: None | str | Unset
        if isinstance(self.update_kind, Unset):
            update_kind = UNSET
        elif isinstance(self.update_kind, ChangeRequestWebhookDetailsUpdateKindType0):
            update_kind = self.update_kind.value
        else:
            update_kind = self.update_kind

        reject_kind: None | str | Unset
        if isinstance(self.reject_kind, Unset):
            reject_kind = UNSET
        elif isinstance(self.reject_kind, ChangeRequestWebhookDetailsRejectKindType0):
            reject_kind = self.reject_kind.value
        else:
            reject_kind = self.reject_kind

        rejected_reason: None | str | Unset
        if isinstance(self.rejected_reason, Unset):
            rejected_reason = UNSET
        else:
            rejected_reason = self.rejected_reason

        rejected_by: None | str | Unset
        if isinstance(self.rejected_by, Unset):
            rejected_by = UNSET
        else:
            rejected_by = self.rejected_by

        approval_count: int | None | Unset
        if isinstance(self.approval_count, Unset):
            approval_count = UNSET
        else:
            approval_count = self.approval_count

        required_approvals: int | None | Unset
        if isinstance(self.required_approvals, Unset):
            required_approvals = UNSET
        else:
            required_approvals = self.required_approvals

        applied_version: int | None | Unset
        if isinstance(self.applied_version, Unset):
            applied_version = UNSET
        else:
            applied_version = self.applied_version

        applied_by: None | str | Unset
        if isinstance(self.applied_by, Unset):
            applied_by = UNSET
        else:
            applied_by = self.applied_by

        comment_id: int | None | Unset
        if isinstance(self.comment_id, Unset):
            comment_id = UNSET
        else:
            comment_id = self.comment_id

        author: None | str | Unset
        if isinstance(self.author, Unset):
            author = UNSET
        else:
            author = self.author

        field_dict: dict[str, Any] = {}
        field_dict.update(self.additional_properties)
        field_dict.update(
            {
                "node_type": node_type,
                "number": number,
            }
        )
        if status is not UNSET:
            field_dict["status"] = status
        if base_version is not UNSET:
            field_dict["base_version"] = base_version
        if title is not UNSET:
            field_dict["title"] = title
        if update_kind is not UNSET:
            field_dict["update_kind"] = update_kind
        if reject_kind is not UNSET:
            field_dict["reject_kind"] = reject_kind
        if rejected_reason is not UNSET:
            field_dict["rejected_reason"] = rejected_reason
        if rejected_by is not UNSET:
            field_dict["rejected_by"] = rejected_by
        if approval_count is not UNSET:
            field_dict["approval_count"] = approval_count
        if required_approvals is not UNSET:
            field_dict["required_approvals"] = required_approvals
        if applied_version is not UNSET:
            field_dict["applied_version"] = applied_version
        if applied_by is not UNSET:
            field_dict["applied_by"] = applied_by
        if comment_id is not UNSET:
            field_dict["comment_id"] = comment_id
        if author is not UNSET:
            field_dict["author"] = author

        return field_dict

    @classmethod
    def from_dict(cls: type[T], src_dict: Mapping[str, Any]) -> T:
        d = dict(src_dict)
        node_type = d.pop("node_type")

        number = d.pop("number")

        def _parse_status(data: object) -> None | str | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            return cast(None | str | Unset, data)

        status = _parse_status(d.pop("status", UNSET))

        def _parse_base_version(data: object) -> int | None | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            return cast(int | None | Unset, data)

        base_version = _parse_base_version(d.pop("base_version", UNSET))

        def _parse_title(data: object) -> None | str | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            return cast(None | str | Unset, data)

        title = _parse_title(d.pop("title", UNSET))

        def _parse_update_kind(data: object) -> ChangeRequestWebhookDetailsUpdateKindType0 | None | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            try:
                if not isinstance(data, str):
                    raise TypeError()
                update_kind_type_0 = ChangeRequestWebhookDetailsUpdateKindType0(data)

                return update_kind_type_0
            except (TypeError, ValueError, AttributeError, KeyError):
                pass
            return cast(ChangeRequestWebhookDetailsUpdateKindType0 | None | Unset, data)

        update_kind = _parse_update_kind(d.pop("update_kind", UNSET))

        def _parse_reject_kind(data: object) -> ChangeRequestWebhookDetailsRejectKindType0 | None | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            try:
                if not isinstance(data, str):
                    raise TypeError()
                reject_kind_type_0 = ChangeRequestWebhookDetailsRejectKindType0(data)

                return reject_kind_type_0
            except (TypeError, ValueError, AttributeError, KeyError):
                pass
            return cast(ChangeRequestWebhookDetailsRejectKindType0 | None | Unset, data)

        reject_kind = _parse_reject_kind(d.pop("reject_kind", UNSET))

        def _parse_rejected_reason(data: object) -> None | str | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            return cast(None | str | Unset, data)

        rejected_reason = _parse_rejected_reason(d.pop("rejected_reason", UNSET))

        def _parse_rejected_by(data: object) -> None | str | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            return cast(None | str | Unset, data)

        rejected_by = _parse_rejected_by(d.pop("rejected_by", UNSET))

        def _parse_approval_count(data: object) -> int | None | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            return cast(int | None | Unset, data)

        approval_count = _parse_approval_count(d.pop("approval_count", UNSET))

        def _parse_required_approvals(data: object) -> int | None | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            return cast(int | None | Unset, data)

        required_approvals = _parse_required_approvals(d.pop("required_approvals", UNSET))

        def _parse_applied_version(data: object) -> int | None | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            return cast(int | None | Unset, data)

        applied_version = _parse_applied_version(d.pop("applied_version", UNSET))

        def _parse_applied_by(data: object) -> None | str | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            return cast(None | str | Unset, data)

        applied_by = _parse_applied_by(d.pop("applied_by", UNSET))

        def _parse_comment_id(data: object) -> int | None | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            return cast(int | None | Unset, data)

        comment_id = _parse_comment_id(d.pop("comment_id", UNSET))

        def _parse_author(data: object) -> None | str | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            return cast(None | str | Unset, data)

        author = _parse_author(d.pop("author", UNSET))

        change_request_webhook_details = cls(
            node_type=node_type,
            number=number,
            status=status,
            base_version=base_version,
            title=title,
            update_kind=update_kind,
            reject_kind=reject_kind,
            rejected_reason=rejected_reason,
            rejected_by=rejected_by,
            approval_count=approval_count,
            required_approvals=required_approvals,
            applied_version=applied_version,
            applied_by=applied_by,
            comment_id=comment_id,
            author=author,
        )

        change_request_webhook_details.additional_properties = d
        return change_request_webhook_details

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
