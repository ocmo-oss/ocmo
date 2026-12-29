from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [
        ("core", "0022_sync_permissions_schema_transformator_actions"),
    ]

    operations = [
        migrations.AddField(
            model_name="namespace",
            name="transformators_enabled",
            field=models.BooleanField(default=False),
        ),
    ]
