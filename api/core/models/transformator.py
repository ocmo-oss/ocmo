from django.core.validators import RegexValidator
from django.db import models

# No leading underscore: such names are reserved for built-in paths in permission checks.
TRANSFORMATOR_NAME_PATTERN = r"^[A-Za-z0-9][A-Za-z0-9_-]*$"


class Transformator(models.Model):
    """User-supplied Python function applied to config data during resolve."""

    class Type(models.TextChoices):
        SIMPLE = "simple", "Simple"
        GLOBAL = "global", "Global"

    namespace = models.ForeignKey(
        "core.Namespace",
        on_delete=models.DB_CASCADE,
        related_name="transformators",
    )
    name = models.CharField(
        max_length=100,
        validators=[
            RegexValidator(
                TRANSFORMATOR_NAME_PATTERN,
                "Use letters, digits, hyphens and underscores; start with a letter or digit.",
            )
        ],
    )
    type = models.CharField(max_length=16, choices=Type.choices, default=Type.SIMPLE)
    description = models.TextField(max_length=4096, default="", blank=True)
    code = models.TextField()
    revision = models.PositiveIntegerField(default=1)
    updated_by = models.CharField(max_length=512, default="", blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(fields=["namespace", "name"], name="core_transformator_unique_name"),
        ]
        indexes = [models.Index(fields=["namespace", "type"])]
        ordering = ["name"]

    def __str__(self):
        return f"{self.namespace.name}::transformator::{self.name}"
