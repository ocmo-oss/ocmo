"""Helpers for Django data migrations."""

from __future__ import annotations


def namespace_for_runpython(historical_namespace) -> object:
    """Build a live ``Namespace`` from a migration ``apps.get_model`` instance.

    TreeManager and related code require the real model class for FK filters.
    Querying the live model during an older migration would SELECT columns that
    do not exist yet; copying fields from the historical row avoids both issues.
    """
    from core.models import Namespace

    values = {f.attname: getattr(historical_namespace, f.attname) for f in historical_namespace._meta.fields}
    return Namespace(**values)