"""Reusable permission classes for RBAC.

These check ``request.user.role`` against a set of allowed roles. Object-level
scoping (e.g. "technician can only see assigned work orders") is applied in the
view's ``get_queryset`` — keep permission classes cheap and coarse here.
"""
from __future__ import annotations

from rest_framework.permissions import SAFE_METHODS, BasePermission

from apps.accounts.constants import Role


class IsAuthenticatedActive(BasePermission):
    def has_permission(self, request, view):
        return bool(request.user and request.user.is_authenticated and request.user.is_active)


class HasRole(BasePermission):
    """Allow only users whose role is in ``allowed_roles`` (set on the view)."""

    def has_permission(self, request, view):
        user = request.user
        if not (user and user.is_authenticated):
            return False
        allowed = getattr(view, "allowed_roles", None)
        if not allowed:
            return True
        return user.role in allowed


class IsAdmin(BasePermission):
    def has_permission(self, request, view):
        return bool(
            request.user and request.user.is_authenticated and request.user.role == Role.ADMIN
        )


class IsAdminOrDispatcher(BasePermission):
    def has_permission(self, request, view):
        return bool(
            request.user
            and request.user.is_authenticated
            and request.user.role in {Role.ADMIN, Role.DISPATCHER}
        )


class IsAdminOrReadOnly(BasePermission):
    def has_permission(self, request, view):
        if request.method in SAFE_METHODS:
            return bool(request.user and request.user.is_authenticated)
        return bool(
            request.user and request.user.is_authenticated and request.user.role == Role.ADMIN
        )
