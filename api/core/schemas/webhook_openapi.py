"""OpenAPI 3.1 payload schemas for outbound OCMO webhooks (``ocmo`` preset).

Documentation-only — does not affect runtime dispatch. Shapes mirror
``WebhookManager.build_ocmo`` and ``@webhook`` hooks in managers.
"""

from __future__ import annotations

from typing import Literal

from ninja import Schema
from pydantic import Field

from .responses import PropagationResultSchema


class OcmoWebhookActor(Schema):
    type: str = Field(..., description="``user`` or ``resolver``", examples=["user"])
    name: str | None = Field(default=None, description="Display name or resolver name")
    email: str | None = Field(default=None, description="Email (users only)", examples=["alice@example.com"])


class OcmoWebhookEnvelope(Schema):
    namespace: str = Field(..., examples=["prod"])
    path: str | None = Field(
        default=None,
        description="Affected tree path without a leading slash. ``null`` for ``namespace.updated``.",
        examples=["app/web"],
    )
    version: int | None = Field(
        default=None,
        description="Config/template/secret/resolver version, or change-request number for ``change_request.*``.",
        examples=[8],
    )
    tag: str | None = Field(
        default=None,
        description="Tag name for ``*.tagged`` events (set or removed). Omitted when not applicable.",
    )
    actor: OcmoWebhookActor
    timestamp: str = Field(..., description="ISO 8601 UTC.", examples=["2026-08-24T18:42:11Z"])


class LockWebhookDetails(Schema):
    reason: str | None = None
    expires_at: str | None = Field(None, description="ISO 8601 when the lock expires.")
    locked_by: str | None = None
    created_at: str | None = Field(None, description="ISO 8601.")
    updated_at: str | None = Field(None, description="ISO 8601.")


class SecretResolvedWebhookDetails(Schema):
    config_path: str = Field(..., description="Config being resolved.")
    ref: str = Field(..., description="Secret reference from the resolve request.")


class ChangeRequestWebhookDetails(Schema):
    node_type: str = Field(..., description="``config``, ``template``, or ``secret``.")
    number: int = Field(..., description="Change-request number (same as payload ``version``).")
    status: str | None = Field(None, description="CR status at event time.")
    base_version: int | None = Field(None, description="Item version the CR was opened against.")
    title: str | None = None
    update_kind: Literal["content", "metadata"] | None = Field(
        None,
        description="Present on ``change_request.updated`` — which fields changed.",
    )
    reject_kind: Literal["user", "system", "withdrawn"] | None = Field(
        None,
        description="Present on ``change_request.rejected``.",
    )
    rejected_reason: str | None = Field(None, description="Human or system reason when rejected.")
    rejected_by: str | None = Field(None, description="Actor email or ``system``.")
    approval_count: int | None = Field(None, description="Approvals recorded after approve/unapprove.")
    required_approvals: int | None = Field(
        None,
        description="Namespace ``change_requests_required_approvals`` at event time.",
    )
    applied_version: int | None = Field(None, description="New item version after apply.")
    applied_by: str | None = None
    comment_id: int | None = Field(None, description="New comment id on ``change_request.comment.created``.")
    author: str | None = Field(None, description="Comment author email on ``change_request.comment.created``.")


# --- Tree lifecycle (no details) ---


class ConfigCreatedWebhook(OcmoWebhookEnvelope):
    event: Literal["config.created"] = "config.created"


class ConfigUpdatedWebhook(OcmoWebhookEnvelope):
    event: Literal["config.updated"] = "config.updated"


class ConfigDeletedWebhook(OcmoWebhookEnvelope):
    event: Literal["config.deleted"] = "config.deleted"


class ConfigResolvedWebhook(OcmoWebhookEnvelope):
    event: Literal["config.resolved"] = "config.resolved"


class ResolverCreatedWebhook(OcmoWebhookEnvelope):
    event: Literal["resolver.created"] = "resolver.created"


class ResolverUpdatedWebhook(OcmoWebhookEnvelope):
    event: Literal["resolver.updated"] = "resolver.updated"


class SecretCreatedWebhook(OcmoWebhookEnvelope):
    event: Literal["secret.created"] = "secret.created"


class SecretUpdatedWebhook(OcmoWebhookEnvelope):
    event: Literal["secret.updated"] = "secret.updated"


class SecretDeletedWebhook(OcmoWebhookEnvelope):
    event: Literal["secret.deleted"] = "secret.deleted"


class NamespaceUpdatedWebhook(OcmoWebhookEnvelope):
    event: Literal["namespace.updated"] = "namespace.updated"


# --- Tagging (top-level tag + version; no details) ---


class ConfigTaggedWebhook(OcmoWebhookEnvelope):
    event: Literal["config.tagged"] = "config.tagged"


class SecretTaggedWebhook(OcmoWebhookEnvelope):
    event: Literal["secret.tagged"] = "secret.tagged"


# --- Events with typed details ---


class SecretResolvedWebhook(OcmoWebhookEnvelope):
    event: Literal["secret.resolved"] = "secret.resolved"
    details: SecretResolvedWebhookDetails


class LockCreatedWebhook(OcmoWebhookEnvelope):
    event: Literal["lock.created"] = "lock.created"
    details: LockWebhookDetails


class LockUpdatedWebhook(OcmoWebhookEnvelope):
    event: Literal["lock.updated"] = "lock.updated"
    details: LockWebhookDetails


class LockDeletedWebhook(OcmoWebhookEnvelope):
    event: Literal["lock.deleted"] = "lock.deleted"
    details: LockWebhookDetails


class PropagationTriggeredWebhook(OcmoWebhookEnvelope):
    event: Literal["propagation.triggered"] = "propagation.triggered"
    details: PropagationResultSchema


class ChangeRequestCreatedWebhook(OcmoWebhookEnvelope):
    event: Literal["change_request.created"] = "change_request.created"
    details: ChangeRequestWebhookDetails


class ChangeRequestUpdatedWebhook(OcmoWebhookEnvelope):
    event: Literal["change_request.updated"] = "change_request.updated"
    details: ChangeRequestWebhookDetails


class ChangeRequestApprovedWebhook(OcmoWebhookEnvelope):
    event: Literal["change_request.approved"] = "change_request.approved"
    details: ChangeRequestWebhookDetails


class ChangeRequestUnapprovedWebhook(OcmoWebhookEnvelope):
    event: Literal["change_request.unapproved"] = "change_request.unapproved"
    details: ChangeRequestWebhookDetails


class ChangeRequestRejectedWebhook(OcmoWebhookEnvelope):
    event: Literal["change_request.rejected"] = "change_request.rejected"
    details: ChangeRequestWebhookDetails


class ChangeRequestAppliedWebhook(OcmoWebhookEnvelope):
    event: Literal["change_request.applied"] = "change_request.applied"
    details: ChangeRequestWebhookDetails


class ChangeRequestCommentCreatedWebhook(OcmoWebhookEnvelope):
    event: Literal["change_request.comment.created"] = "change_request.comment.created"
    details: ChangeRequestWebhookDetails


WEBHOOK_OPENAPI_SPECS: tuple[tuple[str, type[Schema], str, str], ...] = (
    (
        "config.created",
        ConfigCreatedWebhook,
        "Config or template created",
        "Emitted when a new config or template path is created (same event name for both).",
    ),
    (
        "config.updated",
        ConfigUpdatedWebhook,
        "Config or template updated",
        "Emitted when config or template content changes (new version).",
    ),
    (
        "config.deleted",
        ConfigDeletedWebhook,
        "Config, template, or version deleted",
        "Emitted after a successful delete (not on preview-only calls).",
    ),
    (
        "config.tagged",
        ConfigTaggedWebhook,
        "Config or template tag changed",
        "Tag set points ``version`` at the tagged revision; tag delete leaves ``version`` unset.",
    ),
    (
        "config.resolved",
        ConfigResolvedWebhook,
        "Config resolved",
        "Emitted after a successful ``~resolve`` (skipped for trace-only or draft resolves).",
    ),
    (
        "resolver.created",
        ResolverCreatedWebhook,
        "Resolver created",
        "New resolver path under the namespace.",
    ),
    (
        "resolver.updated",
        ResolverUpdatedWebhook,
        "Resolver updated",
        "Resolver configuration content changed.",
    ),
    (
        "secret.created",
        SecretCreatedWebhook,
        "Secret created",
        "Secret value is never included in the payload.",
    ),
    (
        "secret.updated",
        SecretUpdatedWebhook,
        "Secret updated",
        "New secret version saved; plaintext is never included.",
    ),
    (
        "secret.deleted",
        SecretDeletedWebhook,
        "Secret or version deleted",
        "Emitted after a successful delete.",
    ),
    (
        "secret.tagged",
        SecretTaggedWebhook,
        "Secret tag changed",
        "Same semantics as ``config.tagged`` for secrets.",
    ),
    (
        "secret.resolved",
        SecretResolvedWebhook,
        "Secret resolved during config resolve",
        "Fires when credentials are used in resolve (not with ``no-creds``).",
    ),
    (
        "namespace.updated",
        NamespaceUpdatedWebhook,
        "Namespace metadata or tag pointers updated",
        "``path`` is null. Includes changes to ``permissions_tag``, ``webhooks_tag``, etc.",
    ),
    (
        "lock.created",
        LockCreatedWebhook,
        "Tree lock created",
        "``path`` is the locked tree path.",
    ),
    (
        "lock.updated",
        LockUpdatedWebhook,
        "Tree lock replaced",
        "Same lock path with new expiry or reason.",
    ),
    (
        "lock.deleted",
        LockDeletedWebhook,
        "Tree lock removed",
        "Details reflect the removed lock.",
    ),
    (
        "propagation.triggered",
        PropagationTriggeredWebhook,
        "Manual propagation completed",
        "``details`` is the propagation result (source, trigger, per-target status).",
    ),
    (
        "change_request.created",
        ChangeRequestCreatedWebhook,
        "Change request opened",
        "``version`` is the CR number. ``details`` identifies the target item.",
    ),
    (
        "change_request.updated",
        ChangeRequestUpdatedWebhook,
        "Change request updated",
        "``details.update_kind`` is ``content`` or ``metadata``.",
    ),
    (
        "change_request.approved",
        ChangeRequestApprovedWebhook,
        "Change request approved",
        "``details.approval_count`` and ``required_approvals`` reflect quorum progress.",
    ),
    (
        "change_request.unapproved",
        ChangeRequestUnapprovedWebhook,
        "Change request approval withdrawn",
        "``details.approval_count`` updated after removal.",
    ),
    (
        "change_request.rejected",
        ChangeRequestRejectedWebhook,
        "Change request rejected or withdrawn",
        "``details.reject_kind`` is ``user``, ``system``, or ``withdrawn``.",
    ),
    (
        "change_request.applied",
        ChangeRequestAppliedWebhook,
        "Change request merged",
        "``details.applied_version`` is the new item version.",
    ),
    (
        "change_request.comment.created",
        ChangeRequestCommentCreatedWebhook,
        "Change request comment added",
        "Not fired for the initial description on create. Includes ``comment_id`` and ``author``.",
    ),
)
