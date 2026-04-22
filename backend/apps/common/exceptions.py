"""DRF exception handler returning RFC-7807-flavored error responses."""
from __future__ import annotations

import logging

from rest_framework.response import Response
from rest_framework.views import exception_handler as drf_default_handler

logger = logging.getLogger(__name__)


def drf_exception_handler(exc, context):
    response: Response | None = drf_default_handler(exc, context)
    if response is None:
        logger.exception("Unhandled exception in view %s", context.get("view"))
        return None

    payload = {
        "type": exc.__class__.__name__,
        "status": response.status_code,
        "detail": response.data,
    }
    response.data = payload
    return response
