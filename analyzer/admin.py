from django.contrib import admin

from .models import Analysis


@admin.register(Analysis)
class AnalysisAdmin(admin.ModelAdmin):
    list_display = ("id", "score", "created_at")
    readonly_fields = ("score", "result", "created_at")
