from __future__ import annotations

from django.conf import settings
from django.db import models
from django.utils import timezone

from apps.accounts.models import Technician
from apps.common.models import UUIDTimestampedModel
from apps.customers.models import Customer, ServiceLocation
from apps.inventory.models import Part


class WorkOrderStatus(models.TextChoices):
    DRAFT = "DRAFT", "Draft"
    SCHEDULED = "SCHEDULED", "Scheduled"
    EN_ROUTE = "EN_ROUTE", "En route"
    IN_PROGRESS = "IN_PROGRESS", "In progress"
    ON_HOLD = "ON_HOLD", "On hold"
    COMPLETED = "COMPLETED", "Completed"
    CANCELLED = "CANCELLED", "Cancelled"


class WorkOrderPriority(models.TextChoices):
    LOW = "LOW", "Low"
    NORMAL = "NORMAL", "Normal"
    HIGH = "HIGH", "High"
    CRITICAL = "CRITICAL", "Critical"


class AssignmentRole(models.TextChoices):
    LEAD = "LEAD", "Lead"
    ASSIST = "ASSIST", "Assist"


class WorkOrder(UUIDTimestampedModel):
    number = models.CharField(max_length=32, unique=True, editable=False)
    customer = models.ForeignKey(Customer, on_delete=models.PROTECT, related_name="workorders")
    location = models.ForeignKey(
        ServiceLocation, on_delete=models.PROTECT, related_name="workorders"
    )
    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="created_workorders",
    )

    status = models.CharField(
        max_length=16, choices=WorkOrderStatus.choices, default=WorkOrderStatus.DRAFT
    )
    priority = models.CharField(
        max_length=16, choices=WorkOrderPriority.choices, default=WorkOrderPriority.NORMAL
    )
    category = models.CharField(max_length=64, blank=True)
    description = models.TextField(blank=True)

    scheduled_start = models.DateTimeField(null=True, blank=True)
    scheduled_end = models.DateTimeField(null=True, blank=True)
    actual_start = models.DateTimeField(null=True, blank=True)
    actual_end = models.DateTimeField(null=True, blank=True)

    sla_due_at = models.DateTimeField(null=True, blank=True)
    sla_breached = models.BooleanField(default=False)

    total_cost = models.DecimalField(max_digits=12, decimal_places=2, default=0)

    technicians = models.ManyToManyField(
        Technician, through="WorkOrderAssignment", related_name="workorders"
    )

    class Meta:
        ordering = ["-created_at"]
        indexes = [
            models.Index(fields=["status"]),
            models.Index(fields=["priority"]),
            models.Index(fields=["customer"]),
            models.Index(fields=["scheduled_start"]),
            models.Index(fields=["sla_due_at"]),
        ]

    def __str__(self) -> str:
        return self.number

    def save(self, *args, **kwargs) -> None:
        if not self.number:
            year = timezone.now().year
            count = WorkOrder.objects.filter(number__startswith=f"WO-{year}-").count()
            self.number = f"WO-{year}-{count + 1:06d}"
        super().save(*args, **kwargs)


class WorkOrderAssignment(UUIDTimestampedModel):
    workorder = models.ForeignKey(
        WorkOrder, on_delete=models.CASCADE, related_name="assignments"
    )
    technician = models.ForeignKey(
        Technician, on_delete=models.PROTECT, related_name="assignments"
    )
    role = models.CharField(
        max_length=16, choices=AssignmentRole.choices, default=AssignmentRole.LEAD
    )
    assigned_at = models.DateTimeField(auto_now_add=True)
    accepted_at = models.DateTimeField(null=True, blank=True)
    rejected_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["workorder", "technician"], name="uniq_workorder_technician"
            )
        ]
        ordering = ["-assigned_at"]


class Task(UUIDTimestampedModel):
    workorder = models.ForeignKey(WorkOrder, on_delete=models.CASCADE, related_name="tasks")
    order = models.PositiveIntegerField(default=0)
    title = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    completed = models.BooleanField(default=False)
    completed_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="completed_tasks",
    )
    completed_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        ordering = ["order", "created_at"]
        indexes = [models.Index(fields=["workorder", "order"])]

    def mark_complete(self, user) -> None:
        self.completed = True
        self.completed_by = user
        self.completed_at = timezone.now()
        self.save(update_fields=["completed", "completed_by", "completed_at", "updated_at"])


class PartUsage(UUIDTimestampedModel):
    workorder = models.ForeignKey(
        WorkOrder, on_delete=models.CASCADE, related_name="part_usages"
    )
    part = models.ForeignKey(Part, on_delete=models.PROTECT, related_name="usages")
    quantity = models.PositiveIntegerField(default=1)
    unit_price = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    notes = models.CharField(max_length=200, blank=True)

    class Meta:
        ordering = ["-created_at"]
        indexes = [models.Index(fields=["workorder"])]


class Attachment(UUIDTimestampedModel):
    workorder = models.ForeignKey(
        WorkOrder, on_delete=models.CASCADE, related_name="attachments"
    )
    file = models.FileField(upload_to="workorders/%Y/%m/")
    caption = models.CharField(max_length=200, blank=True)
    uploaded_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="uploads",
    )

    class Meta:
        ordering = ["-created_at"]
