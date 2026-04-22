from __future__ import annotations

from django.db import models

from apps.common.models import UUIDTimestampedModel


class PartCategory(UUIDTimestampedModel):
    name = models.CharField(max_length=120, unique=True)
    description = models.TextField(blank=True)

    class Meta:
        ordering = ["name"]
        verbose_name_plural = "Part categories"

    def __str__(self) -> str:
        return self.name


class Part(UUIDTimestampedModel):
    sku = models.CharField(max_length=64, unique=True)
    name = models.CharField(max_length=200)
    category = models.ForeignKey(
        PartCategory, on_delete=models.PROTECT, related_name="parts", null=True, blank=True
    )
    unit_price = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    cost = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    on_hand_qty = models.PositiveIntegerField(default=0)
    reorder_level = models.PositiveIntegerField(default=0)
    is_active = models.BooleanField(default=True)

    class Meta:
        ordering = ["sku"]
        indexes = [models.Index(fields=["category"]), models.Index(fields=["is_active"])]

    def __str__(self) -> str:
        return f"{self.sku} — {self.name}"
