from django.contrib import admin

from .models import Attachment, PartUsage, Task, WorkOrder, WorkOrderAssignment


class AssignmentInline(admin.TabularInline):
    model = WorkOrderAssignment
    extra = 0


class TaskInline(admin.TabularInline):
    model = Task
    extra = 0


class PartUsageInline(admin.TabularInline):
    model = PartUsage
    extra = 0


@admin.register(WorkOrder)
class WorkOrderAdmin(admin.ModelAdmin):
    list_display = ("number", "customer", "status", "priority", "scheduled_start", "sla_due_at")
    list_filter = ("status", "priority")
    search_fields = ("number", "customer__name", "description")
    inlines = [AssignmentInline, TaskInline, PartUsageInline]
    readonly_fields = ("number",)


admin.site.register(Task)
admin.site.register(PartUsage)
admin.site.register(Attachment)
admin.site.register(WorkOrderAssignment)
