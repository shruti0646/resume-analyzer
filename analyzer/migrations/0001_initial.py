import uuid

from django.db import migrations, models


class Migration(migrations.Migration):
    initial = True

    dependencies = []

    operations = [
        migrations.CreateModel(
            name="Analysis",
            fields=[
                ("id", models.UUIDField(default=uuid.uuid4, editable=False,
                                        primary_key=True, serialize=False)),
                ("created_at", models.DateTimeField(auto_now_add=True)),
                ("score", models.PositiveSmallIntegerField()),
                ("result", models.JSONField()),
            ],
            options={"ordering": ["-created_at"], "verbose_name_plural": "analyses"},
        ),
    ]
