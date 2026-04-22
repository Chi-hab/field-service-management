from __future__ import annotations

from django.utils.decorators import method_decorator
from django.views.decorators.cache import cache_page
from django.views.decorators.vary import vary_on_headers
from rest_framework import viewsets
from rest_framework.permissions import IsAuthenticated

from apps.accounts.constants import Role
from apps.common.permissions import IsAdminOrDispatcher

from .models import Customer, ServiceLocation
from .serializers import CustomerSerializer, ServiceLocationSerializer


@method_decorator(vary_on_headers("Authorization"), name="list")
@method_decorator(cache_page(30), name="list")
class CustomerViewSet(viewsets.ModelViewSet):
    queryset = Customer.objects.prefetch_related("locations").select_related("primary_contact")
    serializer_class = CustomerSerializer
    filterset_fields = {"type": ["exact"]}
    search_fields = ("name", "billing_email", "tax_id")
    ordering_fields = ("name", "created_at")
    throttle_scope = "read"

    def get_permissions(self):
        if self.action in {"list", "retrieve"}:
            return [IsAuthenticated()]
        return [IsAdminOrDispatcher()]

    def get_queryset(self):
        qs = super().get_queryset()
        user = self.request.user
        if not user.is_authenticated:
            return qs.none()
        if user.role in {Role.ADMIN, Role.DISPATCHER}:
            return qs
        if user.role == Role.CUSTOMER:
            return qs.filter(primary_contact=user)
        # Technicians see customers tied to their assigned work orders.
        return qs.filter(workorders__assignments__technician__user=user).distinct()


class ServiceLocationViewSet(viewsets.ModelViewSet):
    queryset = ServiceLocation.objects.select_related("customer")
    serializer_class = ServiceLocationSerializer
    filterset_fields = {"customer": ["exact"], "country": ["exact"], "city": ["exact"]}
    search_fields = ("label", "city", "postal_code", "customer__name")
    ordering_fields = ("label", "created_at")
    throttle_scope = "read"

    def get_permissions(self):
        if self.action in {"list", "retrieve"}:
            return [IsAuthenticated()]
        return [IsAdminOrDispatcher()]

    def get_queryset(self):
        qs = super().get_queryset()
        user = self.request.user
        if not user.is_authenticated:
            return qs.none()
        if user.role in {Role.ADMIN, Role.DISPATCHER}:
            return qs
        if user.role == Role.CUSTOMER:
            return qs.filter(customer__primary_contact=user)
        return qs.filter(workorders__assignments__technician__user=user).distinct()
