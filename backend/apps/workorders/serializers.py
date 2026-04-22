"""Writable nested serializers for WorkOrder.

A single ``POST /workorders/`` can create a WorkOrder along with its tasks,
assignments, and part usages. ``PATCH`` on the same endpoint supports the same
nested payload — children are matched by ``id``, missing children are deleted.
"""
from __future__ import annotations

from django.db import transaction
from rest_framework import serializers

from apps.accounts.models import Technician
from apps.customers.models import Customer, ServiceLocation
from apps.timelogs.models import TimeEntry

from .models import (
    Attachment,
    PartUsage,
    Task,
    WorkOrder,
    WorkOrderAssignment,
)


class TaskSerializer(serializers.ModelSerializer):
    id = serializers.UUIDField(required=False)

    class Meta:
        model = Task
        fields = ("id", "order", "title", "description", "completed", "completed_at")
        read_only_fields = ("completed_at",)


class PartUsageSerializer(serializers.ModelSerializer):
    id = serializers.UUIDField(required=False)
    part_name = serializers.CharField(source="part.name", read_only=True)
    part_sku = serializers.CharField(source="part.sku", read_only=True)

    class Meta:
        model = PartUsage
        fields = ("id", "part", "part_sku", "part_name", "quantity", "unit_price", "notes")


class WorkOrderAssignmentSerializer(serializers.ModelSerializer):
    id = serializers.UUIDField(required=False)
    technician_name = serializers.SerializerMethodField(read_only=True)

    class Meta:
        model = WorkOrderAssignment
        fields = (
            "id",
            "technician",
            "technician_name",
            "role",
            "assigned_at",
            "accepted_at",
            "rejected_at",
        )
        read_only_fields = ("assigned_at",)

    def get_technician_name(self, obj):
        u = obj.technician.user
        return (u.get_full_name() or u.email) if u else obj.technician.employee_code


class TimeEntrySerializer(serializers.ModelSerializer):
    duration_minutes = serializers.IntegerField(read_only=True)

    class Meta:
        model = TimeEntry
        fields = (
            "id",
            "workorder",
            "technician",
            "started_at",
            "ended_at",
            "duration_minutes",
            "notes",
            "created_at",
        )
        read_only_fields = ("id", "created_at", "duration_minutes")


class AttachmentSerializer(serializers.ModelSerializer):
    class Meta:
        model = Attachment
        fields = ("id", "workorder", "file", "caption", "uploaded_by", "created_at")
        read_only_fields = ("id", "uploaded_by", "created_at")


class WorkOrderSerializer(serializers.ModelSerializer):
    tasks = TaskSerializer(many=True, required=False)
    assignments = WorkOrderAssignmentSerializer(many=True, required=False)
    part_usages = PartUsageSerializer(many=True, required=False)

    customer_name = serializers.CharField(source="customer.name", read_only=True)
    location_label = serializers.CharField(source="location.label", read_only=True)

    class Meta:
        model = WorkOrder
        fields = (
            "id",
            "number",
            "customer",
            "customer_name",
            "location",
            "location_label",
            "created_by",
            "status",
            "priority",
            "category",
            "description",
            "scheduled_start",
            "scheduled_end",
            "actual_start",
            "actual_end",
            "sla_due_at",
            "sla_breached",
            "total_cost",
            "tasks",
            "assignments",
            "part_usages",
            "created_at",
            "updated_at",
        )
        read_only_fields = (
            "id",
            "number",
            "created_by",
            "sla_breached",
            "total_cost",
            "created_at",
            "updated_at",
        )

    def validate(self, attrs):
        customer: Customer | None = attrs.get("customer") or (self.instance.customer if self.instance else None)
        location: ServiceLocation | None = attrs.get("location") or (self.instance.location if self.instance else None)
        if customer and location and location.customer_id != customer.id:
            raise serializers.ValidationError(
                {"location": "Service location must belong to the selected customer."}
            )
        return attrs

    @transaction.atomic
    def create(self, validated_data):
        tasks = validated_data.pop("tasks", [])
        assignments = validated_data.pop("assignments", [])
        part_usages = validated_data.pop("part_usages", [])
        request = self.context.get("request")
        if request and request.user.is_authenticated:
            validated_data["created_by"] = request.user

        wo = WorkOrder.objects.create(**validated_data)
        for item in tasks:
            item.pop("id", None)
            Task.objects.create(workorder=wo, **item)
        for item in assignments:
            item.pop("id", None)
            WorkOrderAssignment.objects.create(workorder=wo, **item)
        for item in part_usages:
            item.pop("id", None)
            if not item.get("unit_price"):
                item["unit_price"] = item["part"].unit_price
            PartUsage.objects.create(workorder=wo, **item)
        return wo

    @transaction.atomic
    def update(self, instance, validated_data):
        tasks = validated_data.pop("tasks", None)
        assignments = validated_data.pop("assignments", None)
        part_usages = validated_data.pop("part_usages", None)

        for attr, value in validated_data.items():
            setattr(instance, attr, value)
        instance.save()

        if tasks is not None:
            self._sync_children(instance, Task, tasks, "workorder")
        if assignments is not None:
            self._sync_children(instance, WorkOrderAssignment, assignments, "workorder")
        if part_usages is not None:
            for item in part_usages:
                if not item.get("unit_price"):
                    item["unit_price"] = item["part"].unit_price
            self._sync_children(instance, PartUsage, part_usages, "workorder")

        return instance

    @staticmethod
    def _sync_children(parent, model, items: list[dict], parent_field: str) -> None:
        existing = {str(obj.id): obj for obj in model.objects.filter(**{parent_field: parent})}
        seen: set[str] = set()
        for item in items:
            raw_id = item.pop("id", None)
            child_id = str(raw_id) if raw_id else None
            if child_id and child_id in existing:
                target = existing[child_id]
                for attr, value in item.items():
                    setattr(target, attr, value)
                target.save()
                seen.add(child_id)
            else:
                model.objects.create(**{parent_field: parent}, **item)
        for child_id, obj in existing.items():
            if child_id not in seen:
                obj.delete()


class WorkOrderAssignActionSerializer(serializers.Serializer):
    technician_id = serializers.UUIDField()
    role = serializers.ChoiceField(choices=["LEAD", "ASSIST"], default="LEAD")

    def validate_technician_id(self, value):
        if not Technician.objects.filter(pk=value).exists():
            raise serializers.ValidationError("Technician does not exist.")
        return value


class WorkOrderStatusActionSerializer(serializers.Serializer):
    note = serializers.CharField(required=False, allow_blank=True, max_length=500)
