import uuid

from django.conf import settings
from django.db import models


class Analysis(models.Model):
    # A random UUID, so result addresses cannot be guessed by counting.
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey(settings.AUTH_USER_MODEL, null=True, on_delete=models.CASCADE)
    job_title = models.CharField(max_length=100, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    score = models.PositiveSmallIntegerField()
    result = models.JSONField()

    class Meta:
        ordering = ["-created_at"]
        verbose_name_plural = "analyses"

    def __str__(self):
        return f"{self.score}% on {self.created_at:%Y-%m-%d}"


class Usage(models.Model):
    """One row per analysis run. Deleting a report does not give the credit back."""
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    created_at = models.DateTimeField(auto_now_add=True)
