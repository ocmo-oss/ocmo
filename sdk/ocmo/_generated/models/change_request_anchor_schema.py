from __future__ import annotations

from collections.abc import Mapping
from typing import Any, TypeVar, cast

from attrs import define as _attrs_define

from ..types import UNSET, Unset

T = TypeVar("T", bound="ChangeRequestAnchorSchema")


@_attrs_define
class ChangeRequestAnchorSchema:
    """
    Attributes:
        start_line (int): 1-based start line in CR content
        end_line (int | None | Unset): 1-based end line (inclusive); defaults to start_line when omitted
    """

    start_line: int
    end_line: int | None | Unset = UNSET

    def to_dict(self) -> dict[str, Any]:
        start_line = self.start_line

        end_line: int | None | Unset
        if isinstance(self.end_line, Unset):
            end_line = UNSET
        else:
            end_line = self.end_line

        field_dict: dict[str, Any] = {}

        field_dict.update(
            {
                "start_line": start_line,
            }
        )
        if end_line is not UNSET:
            field_dict["end_line"] = end_line

        return field_dict

    @classmethod
    def from_dict(cls: type[T], src_dict: Mapping[str, Any]) -> T:
        d = dict(src_dict)
        start_line = d.pop("start_line")

        def _parse_end_line(data: object) -> int | None | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            return cast(int | None | Unset, data)

        end_line = _parse_end_line(d.pop("end_line", UNSET))

        change_request_anchor_schema = cls(
            start_line=start_line,
            end_line=end_line,
        )

        return change_request_anchor_schema
