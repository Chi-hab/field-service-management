"""Object-level permissions for WorkOrder resources."""
from __future__ import annotations

from rest_framework.permissions import SAFE_METHODS, BasePermission

from apps.accounts.constants import Role


class WorkOrderAccessPolicy(BasePermission):
    """Coarse method-level check; ``get_queryset`` does the row-level scoping.

    - ADMIN / DISPATCHER: full access.
    - TECHNICIAN: read + write (status transitions, tasks, time entries) on assigned WOs.
    - CUSTOMER: read own WOs, create new WOs against own locations.
    """

    def has_permission(self, request, view):
        user = request.user
        if not (user and user.is_authenticated):
            return False
        if user.role in {Role.ADMIN, Role.DISPATCHER}:
            return True
        if user.role == Role.TECHNICIAN:
            return True
        if user.role == Role.CUSTOMER:
            if request.method in SAFE_METHODS:
                return True
            return view.action in {"create"}
        return False

    def has_object_permission(self, request, view, obj):
        user = request.user
        if user.role in {Role.ADMIN, Role.DISPATCHER}:
            return True
        if user.role == Role.TECHNICIAN:
            return obj.assignments.filter(technician__user=user).exists()
        if user.role == Role.CUSTOMER:
            if request.method in SAFE_METHODS:
                return obj.customer.primary_contact_id == user.id
            return False
        return False
