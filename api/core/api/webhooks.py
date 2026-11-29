"""OpenAPI 3.1 webhook documentation for outbound OCMO events.

Each entry describes the JSON body for the ``ocmo`` payload preset. Runtime
dispatch is unchanged — see ``core/managers/webhook/main.py``.
"""

from __future__ import annotations

from ninja import Router

from ..constants.webhook_events import WEBHOOK_EVENTS
from ..schemas.webhook_openapi import WEBHOOK_OPENAPI_SPECS

router = Router()

_registered = {event for event, *_ in WEBHOOK_OPENAPI_SPECS}
_missing = set(WEBHOOK_EVENTS) - _registered
_extra = _registered - set(WEBHOOK_EVENTS)
if _missing or _extra:
    raise RuntimeError(
        f"WEBHOOK_OPENAPI_SPECS out of sync with WEBHOOK_EVENTS: missing={sorted(_missing)!r}, extra={sorted(_extra)!r}"
    )

for _event, _schema, _summary, _description in WEBHOOK_OPENAPI_SPECS:
    router.webhook(_event, summary=_summary, description=_description)(_schema)
