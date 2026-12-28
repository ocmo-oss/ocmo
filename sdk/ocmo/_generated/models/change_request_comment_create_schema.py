from __future__ import annotations

from collections.abc import Mapping
from typing import TYPE_CHECKING, Any, TypeVar, cast

from attrs import define as _attrs_define

from ..types import UNSET, Unset

if TYPE_CHECKING:
    from ..models.change_request_anchor_schema import ChangeRequestAnchorSchema


T = TypeVar("T", bound="ChangeRequestCommentCreateSchema")


@_attrs_define
class ChangeRequestCommentCreateSchema:
    """
    Attributes:
        body (str):
        anchor (ChangeRequestAnchorSchema | None | Unset):
    """

    body: str
    anchor: ChangeRequestAnchorSchema | None | Unset = UNSET

    def to_dict(self) -> dict[str, Any]:
        from ..models.change_request_anchor_schema import ChangeRequestAnchorSchema  # noqa: PLC0415

        body = self.body

        anchor: dict[str, Any] | None | Unset
        if isinstance(self.anchor, Unset):
            anchor = UNSET
        elif isinstance(self.anchor, ChangeRequestAnchorSchema):
            anchor = self.anchor.to_dict()
        else:
            anchor = self.anchor

        field_dict: dict[str, Any] = {}

        field_dict.update(
            {
                "body": body,
            }
        )
        if anchor is not UNSET:
            field_dict["anchor"] = anchor

        return field_dict

    @classmethod
    def from_dict(cls: type[T], src_dict: Mapping[str, Any]) -> T:
        from ..models.change_request_anchor_schema import ChangeRequestAnchorSchema  # noqa: PLC0415

        d = dict(src_dict)
        body = d.pop("body")

        def _parse_anchor(data: object) -> ChangeRequestAnchorSchema | None | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            try:
                if not isinstance(data, dict):
                    raise TypeError()
                anchor_type_0 = ChangeRequestAnchorSchema.from_dict(data)

                return anchor_type_0
            except (TypeError, ValueError, AttributeError, KeyError):
                pass
            return cast(ChangeRequestAnchorSchema | None | Unset, data)

        anchor = _parse_anchor(d.pop("anchor", UNSET))

        change_request_comment_create_schema = cls(
            body=body,
            anchor=anchor,
        )

        return change_request_comment_create_schema
