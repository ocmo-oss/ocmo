"""Sync _permissions.schema so policies can use the transformator actions."""

from __future__ import annotations

from django.db import migrations


def sync_permissions_schema_transformator_actions(apps, schema_editor):
    from core.models import Namespace
    from core.utils.namespace_special_configs import sync_permissions_webhooks_schema_configs

    HistoricalNamespace = apps.get_model("core", "Namespace")
    for historical in HistoricalNamespace.objects.all().iterator():
        values = {f.attname: getattr(historical, f.attname) for f in historical._meta.fields}
        sync_permissions_webhooks_schema_configs(Namespace(**values))


class Migration(migrations.Migration):
    dependencies = [
        ("core", "0021_transformator"),
    ]

    operations = [
        migrations.RunPython(
            sync_permissions_schema_transformator_actions,
            migrations.RunPython.noop,
        ),
    ]
