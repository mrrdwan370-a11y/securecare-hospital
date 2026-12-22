from django.contrib import admin

from .models import AuditLog


@admin.register(AuditLog)
class AuditLogAdmin(admin.ModelAdmin):
    list_display = ("created_at", "action", "username_snapshot", "description", "severity", "ip_address")
    list_filter = ("severity", "action")
    search_fields = ("username_snapshot", "description", "action")
    readonly_fields = ("user", "username_snapshot", "action", "description", "model_name",
                       "object_id", "ip_address", "severity", "created_at")

    def has_add_permission(self, request):
        return False

    def has_change_permission(self, request, obj=None):
        return False
