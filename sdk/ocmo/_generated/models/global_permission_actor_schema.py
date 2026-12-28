from __future__ import annotations

from collections.abc import Mapping
from typing import TYPE_CHECKING, Any, Literal, TypeVar, cast

from attrs import define as _attrs_define

if TYPE_CHECKING:
    from ..models.global_permission_actor_schema_claims import GlobalPermissionActorSchemaClaims


T = TypeVar("T", bound="GlobalPermissionActorSchema")


@_attrs_define
class GlobalPermissionActorSchema:
    """
    Attributes:
        kind (Literal['User']):
        claims (GlobalPermissionActorSchemaClaims):
    """

    kind: Literal["User"]
    claims: GlobalPermissionActorSchemaClaims

    def to_dict(self) -> dict[str, Any]:
        kind = self.kind

        claims = self.claims.to_dict()

        field_dict: dict[str, Any] = {}

        field_dict.update(
            {
                "kind": kind,
                "claims": claims,
            }
        )

        return field_dict

    @classmethod
    def from_dict(cls: type[T], src_dict: Mapping[str, Any]) -> T:
        from ..models.global_permission_actor_schema_claims import GlobalPermissionActorSchemaClaims  # noqa: PLC0415

        d = dict(src_dict)
        kind = cast(Literal["User"], d.pop("kind"))
        if kind != "User":
            raise ValueError(f"kind must match const 'User', got '{kind}'")

        claims = GlobalPermissionActorSchemaClaims.from_dict(d.pop("claims"))

        global_permission_actor_schema = cls(
            kind=kind,
            claims=claims,
        )

        return global_permission_actor_schema
