from __future__ import annotations

from django.db.models import Prefetch
from django.utils import timezone
from django.utils.decorators import method_decorator
from django.views.decorators.cache import cache_page
from django.views.decorators.vary import vary_on_headers
from rest_framework import status, viewsets
from rest_framework.decorators import action
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from apps.accounts.constants import Role
from apps.accounts.models import Technician
from apps.timelogs.models import TimeEntry

from .filters import WorkOrderFilter
from .models import (
    Attachment,
    PartUsage,
    Task,
    WorkOrder,
    WorkOrderAssignment,
    WorkOrderStatus,
)
from .permissions import WorkOrderAccessPolicy
from .serializers import (
    AttachmentSerializer,
    PartUsageSerializer,
    TimeEntrySerializer,
    WorkOrderAssignActionSerializer,
    WorkOrderSerializer,
    WorkOrderStatusActionSerializer,
)


@method_decorator(vary_on_headers("Authorization"), name="list")
@method_decorator(cache_page(15), name="list")
class WorkOrderViewSet(viewsets.ModelViewSet):
    serializer_class = WorkOrderSerializer
    permission_classes = (IsAuthenticated, WorkOrderAccessPolicy)
    filterset_class = WorkOrderFilter
    search_fields = ("number", "description", "customer__name", "location__label")
    ordering_fields = ("created_at", "scheduled_start", "sla_due_at", "priority", "status")
    ordering = ("-created_at",)
    throttle_scope = "read"

    def get_queryset(self):
        user = self.request.user
        if not user.is_authenticated:
            return WorkOrder.objects.none()

        qs = (
            WorkOrder.objects.select_related("customer", "location", "created_by")
            .prefetch_related(
                "tasks",
                "part_usages__part",
                Prefetch(
                    "assignments",
                    queryset=WorkOrderAssignment.objects.select_related("technician__user"),
                ),
            )
        )
        if user.role in {Role.ADMIN, Role.DISPATCHER}:
            return qs
        if user.role == Role.TECHNICIAN:
            return qs.filter(assignments__technician__user=user).distinct()
        if user.role == Role.CUSTOMER:
            return qs.filter(customer__primary_contact=user)
        return qs.none()

    def get_throttles(self):
        if self.action in {"create", "update", "partial_update", "destroy", "assign", "start", "complete", "cancel"}:
            self.throttle_scope = "write"
        return super().get_throttles()

    # --- custom actions ---

    @action(detail=True, methods=["post"])
    def assign(self, request, pk=None):
        wo = self.get_object()
        serializer = WorkOrderAssignActionSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        technician = Technician.objects.get(pk=serializer.validated_data["technician_id"])
        assignment, _ = WorkOrderAssignment.objects.get_or_create(
            workorder=wo,
            technician=technician,
            defaults={"role": serializer.validated_data["role"]},
        )
        if wo.status == WorkOrderStatus.DRAFT:
            wo.status = WorkOrderStatus.SCHEDULED
            wo.save(update_fields=["status", "updated_at"])
        return Response(WorkOrderSerializer(wo, context={"request": request}).data)

    @action(detail=True, methods=["post"])
    def start(self, request, pk=None):
        wo = self.get_object()
        WorkOrderStatusActionSerializer(data=request.data).is_valid(raise_exception=True)
        wo.status = WorkOrderStatus.IN_PROGRESS
        wo.actual_start = wo.actual_start or timezone.now()
        wo.save(update_fields=["status", "actual_start", "updated_at"])
        return Response(WorkOrderSerializer(wo, context={"request": request}).data)

    @action(detail=True, methods=["post"])
    def complete(self, request, pk=None):
        wo = self.get_object()
        WorkOrderStatusActionSerializer(data=request.data).is_valid(raise_exception=True)
        wo.status = WorkOrderStatus.COMPLETED
        wo.actual_end = timezone.now()
        wo.save(update_fields=["status", "actual_end", "updated_at"])
        return Response(WorkOrderSerializer(wo, context={"request": request}).data)

    @action(detail=True, methods=["post"])
    def cancel(self, request, pk=None):
        wo = self.get_object()
        WorkOrderStatusActionSerializer(data=request.data).is_valid(raise_exception=True)
        wo.status = WorkOrderStatus.CANCELLED
        wo.save(update_fields=["status", "updated_at"])
        return Response(WorkOrderSerializer(wo, context={"request": request}).data)

    @action(detail=True, methods=["post"], url_path="tasks/(?P<task_id>[^/.]+)/complete")
    def complete_task(self, request, pk=None, task_id=None):
        wo = self.get_object()
        try:
            task = wo.tasks.get(pk=task_id)
        except Task.DoesNotExist:
            return Response({"detail": "Task not found"}, status=status.HTTP_404_NOT_FOUND)
        task.mark_complete(request.user)
        return Response(WorkOrderSerializer(wo, context={"request": request}).data)


class AttachmentViewSet(viewsets.ModelViewSet):
    serializer_class = AttachmentSerializer
    permission_classes = (IsAuthenticated,)
    throttle_scope = "write"

    def get_queryset(self):
        user = self.request.user
        qs = Attachment.objects.select_related("workorder", "uploaded_by")
        if not user.is_authenticated:
            return qs.none()
        if user.role in {Role.ADMIN, Role.DISPATCHER}:
            return qs
        if user.role == Role.TECHNICIAN:
            return qs.filter(workorder__assignments__technician__user=user).distinct()
        return qs.filter(workorder__customer__primary_contact=user)

    def perform_create(self, serializer):
        serializer.save(uploaded_by=self.request.user)


class TimeEntryViewSet(viewsets.ModelViewSet):
    serializer_class = TimeEntrySerializer
    permission_classes = (IsAuthenticated,)
    filterset_fields = {"workorder": ["exact"], "technician": ["exact"]}
    ordering_fields = ("started_at",)
    throttle_scope = "write"

    def get_queryset(self):
        user = self.request.user
        qs = TimeEntry.objects.select_related("workorder", "technician__user")
        if not user.is_authenticated:
            return qs.none()
        if user.role in {Role.ADMIN, Role.DISPATCHER}:
            return qs
        if user.role == Role.TECHNICIAN:
            return qs.filter(technician__user=user)
        return qs.none()


class PartUsageViewSet(viewsets.ModelViewSet):
    serializer_class = PartUsageSerializer
    permission_classes = (IsAuthenticated,)
    filterset_fields = {"workorder": ["exact"], "part": ["exact"]}
    throttle_scope = "write"

    def get_queryset(self):
        user = self.request.user
        qs = PartUsage.objects.select_related("workorder", "part")
        if not user.is_authenticated:
            return qs.none()
        if user.role in {Role.ADMIN, Role.DISPATCHER}:
            return qs
        if user.role == Role.TECHNICIAN:
            return qs.filter(workorder__assignments__technician__user=user).distinct()
        return qs.none()
