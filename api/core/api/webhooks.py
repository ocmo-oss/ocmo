"""OpenAPI 3.1 webhook documentation for outbound OCMO events.

Each entry in the ``webhooks`` section of the generated schema describes the
JSON body that OCMO POSTs to a subscriber URL when the corresponding event
fires with the ``ocmo`` payload preset (the default structured format).

This module is documentation-only: registering these schemas does not affect
how webhooks are dispatched at runtime.  See ``core/managers/webhook/main.py``
for the actual dispatch logic and ``core/constants/webhook_events.py`` for the
full list of event names.
"""

from __future__ import annotations

from typing import Any

from ninja import Router, Schema
from pydantic import Field

from ..constants.webhook_events import WEBHOOK_EVENTS

router = Router()


class OcmoWebhookActor(Schema):
    """Identity of the user or resolver that triggered the event."""

    type: str = Field(..., description="``user`` or ``resolver``", examples=["user"])
    name: str | None = Field(default=None, description="Display name or resolver name", examples=["Alice"])
    email: str | None = Field(default=None, description="Email address (users only)", examples=["alice@example.com"])


class OcmoWebhookPayload(Schema):
    """Standard ``ocmo`` preset payload sent on every outbound webhook POST.

    The ``details`` field carries event-specific data (e.g. the previous tag
    value for ``config.tagged``, or change-request metadata for
    ``change_request.*`` events).
    """

    event: str = Field(..., description="Event name, e.g. ``config.created``", examples=["config.created"])
    namespace: str = Field(..., description="Namespace name", examples=["my-namespace"])
    path: str | None = Field(default=None, description="Tree path of the affected item", examples=["/configs/app"])
    version: int | None = Field(default=None, description="Item version at the time of the event", examples=[3])
    tag: str | None = Field(default=None, description="Active tag name at the time of the event", examples=["stable"])
    actor: OcmoWebhookActor = Field(..., description="Identity that triggered the event")
    timestamp: str = Field(..., description="ISO 8601 UTC timestamp", examples=["2026-11-29T13:00:00Z"])
    details: dict[str, Any] | None = Field(default=None, description="Event-specific extra data (varies by event type)")


# Register every declared event name so each appears in the OpenAPI webhooks
# section.  All events share the same payload structure.
for _event_name in WEBHOOK_EVENTS:
    router.webhook(_event_name)(OcmoWebhookPayload)
