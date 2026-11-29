"""Sync _permissions.schema to list only valid policy action pairs."""

from __future__ import annotations

from django.db import migrations


def sync_permissions_schema_valid_actions(apps, schema_editor):
    from core.migration_helpers import namespace_for_runpython
    from core.utils.namespace_special_configs import sync_permissions_webhooks_schema_configs

    Namespace = apps.get_model("core", "Namespace")
    for historical in Namespace.objects.all().iterator():
        sync_permissions_webhooks_schema_configs(namespace_for_runpython(historical))


class Migration(migrations.Migration):
    dependencies = [
        ("core", "0016_sync_permissions_schema_audit_actions"),
    ]

    operations = [
        migrations.RunPython(
            sync_permissions_schema_valid_actions,
            migrations.RunPython.noop,
        ),
    ]
