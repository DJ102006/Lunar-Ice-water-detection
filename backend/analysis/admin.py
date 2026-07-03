from django.contrib import admin

from analysis.models import LunarAnalysis


@admin.register(LunarAnalysis)
class LunarAnalysisAdmin(admin.ModelAdmin):
    list_display = ("id", "region", "confidence", "created_at")
    list_filter = ("region", "created_at")
    readonly_fields = ("created_at",)
