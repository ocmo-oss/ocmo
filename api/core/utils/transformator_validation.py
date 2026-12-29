"""Save-time checks of a transformator body.

Early feedback for authors; the WASM sandbox is the security boundary.
"""

from __future__ import annotations

from ..exceptions import TransformatorInvalid
from ..tasks.sandbox.guest import rules


def validate_transformator_body(body: str) -> None:
    """Raise ``TransformatorInvalid`` with one message per problem, with line numbers."""
    errors = rules.check_body(body)
    if errors:
        raise TransformatorInvalid([f"Line {line}: {message}" if line else message for line, message in errors])
