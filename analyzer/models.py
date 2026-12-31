import uuid

from django.db import models


class Analysis(models.Model):
    # A random UUID, so result addresses cannot be guessed by counting.
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    created_at = models.DateTimeField(auto_now_add=True)
    score = models.PositiveSmallIntegerField()
    result = models.JSONField()

    class Meta:
        ordering = ["-created_at"]
        verbose_name_plural = "analyses"

    def __str__(self):
        return f"{self.score}% on {self.created_at:%Y-%m-%d}"
