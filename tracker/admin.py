from django.contrib import admin

from .models import DataIssue, StatusHistory


class StatusHistoryInline(admin.TabularInline):
    model = StatusHistory
    extra = 0
    can_delete = False
    readonly_fields = ("from_status", "to_status", "note", "changed_at")


@admin.register(DataIssue)
class DataIssueAdmin(admin.ModelAdmin):
    list_display = (
        "title",
        "dataset",
        "issue_type",
        "severity",
        "status",
        "assignee",
        "updated_at",
    )
    list_filter = ("status", "severity", "issue_type")
    search_fields = ("title", "dataset", "column_name", "description", "assignee")
    readonly_fields = ("created_at", "updated_at", "verified_at")
    inlines = [StatusHistoryInline]


@admin.register(StatusHistory)
class StatusHistoryAdmin(admin.ModelAdmin):
    list_display = ("issue", "from_status", "to_status", "changed_at")
    list_filter = ("from_status", "to_status")
    readonly_fields = ("issue", "from_status", "to_status", "note", "changed_at")
