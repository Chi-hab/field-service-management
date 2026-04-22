"""Lightweight request-level audit log middleware.

Logs every authenticated mutating API request. Keeps the write off the hot path
by deferring to a best-effort save that swallows exceptions.
"""
from __future__ import annotations

import logging

from django.utils.deprecation import MiddlewareMixin

from .models import AuditLog

logger = logging.getLogger(__name__)

_MUTATING = {"POST", "PUT", "PATCH", "DELETE"}


class AuditLogMiddleware(MiddlewareMixin):
    def process_response(self, request, response):
        try:
            if request.method not in _MUTATING:
                return response
            if not request.path.startswith("/api/"):
                return response
            user = getattr(request, "user", None)
            actor = user if getattr(user, "is_authenticated", False) else None
            AuditLog.objects.create(
                actor=actor,
                action={
                    "POST": AuditLog.Action.CREATE,
                    "PUT": AuditLog.Action.UPDATE,
                    "PATCH": AuditLog.Action.UPDATE,
                    "DELETE": AuditLog.Action.DELETE,
                }.get(request.method, AuditLog.Action.OTHER),
                method=request.method,
                path=request.path[:500],
                status_code=response.status_code,
                ip=_client_ip(request),
                user_agent=request.META.get("HTTP_USER_AGENT", "")[:500],
            )
        except Exception:  # noqa: BLE001
            logger.exception("AuditLog write failed (non-fatal)")
        return response


def _client_ip(request):
    xff = request.META.get("HTTP_X_FORWARDED_FOR")
    if xff:
        return xff.split(",")[0].strip()
    return request.META.get("REMOTE_ADDR")
