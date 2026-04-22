"""View mixins."""
from __future__ import annotations

from django.utils.decorators import method_decorator
from django.views.decorators.cache import cache_page
from django.views.decorators.vary import vary_on_headers


def list_cache(timeout: int = 30):
    """Cache list responses per-user by varying on Authorization."""

    def decorator(view_cls):
        view_cls.list = method_decorator(vary_on_headers("Authorization"))(view_cls.list)
        view_cls.list = method_decorator(cache_page(timeout))(view_cls.list)
        return view_cls

    return decorator
