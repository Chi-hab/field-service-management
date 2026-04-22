from __future__ import annotations

from django.db import models

from apps.accounts.models import Technician
from apps.common.models import UUIDTimestampedModel


class TimeEntry(UUIDTimestampedModel):
    """Labor time logged by a technician against a work order.

    The referenced ``workorder`` is resolved lazily to avoid an import cycle.
    """

    workorder = models.ForeignKey(
        "workorders.WorkOrder", on_delete=models.CASCADE, related_name="time_entries"
    )
    technician = models.ForeignKey(Technician, on_delete=models.PROTECT, related_name="time_entries")
    started_at = models.DateTimeField()
    ended_at = models.DateTimeField(null=True, blank=True)
    notes = models.TextField(blank=True)

    class Meta:
        ordering = ["-started_at"]
        indexes = [
            models.Index(fields=["workorder"]),
            models.Index(fields=["technician"]),
        ]

    @property
    def duration_minutes(self) -> int | None:
        if not self.ended_at:
            return None
        delta = self.ended_at - self.started_at
        return int(delta.total_seconds() // 60)
