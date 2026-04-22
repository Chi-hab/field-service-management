from django.contrib import admin

from .models import AuditLog


@admin.register(AuditLog)
class AuditLogAdmin(admin.ModelAdmin):
    list_display = ("created_at", "actor", "action", "method", "path", "status_code")
    list_filter = ("action", "method", "status_code")
    search_fields = ("actor__email", "path", "target_type", "target_id")
    readonly_fields = [f.name for f in AuditLog._meta.fields]
