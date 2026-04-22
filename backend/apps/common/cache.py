"""Cache versioning helpers.

We don't try to enumerate every cache key a view might set; instead we key every
cache entry against a monotonically-increasing *version* for a given model.
``post_save``/``post_delete`` signals bump the version, which effectively
invalidates all cached entries for that model.
"""
from __future__ import annotations

from django.core.cache import cache


def version_key(model_label: str) -> str:
    return f"ver:{model_label}"


def get_version(model_label: str) -> int:
    key = version_key(model_label)
    value = cache.get(key)
    if value is None:
        cache.set(key, 1, timeout=None)
        return 1
    return int(value)


def bump_version(model_label: str) -> int:
    key = version_key(model_label)
    try:
        return cache.incr(key)
    except ValueError:
        cache.set(key, 2, timeout=None)
        return 2


def cache_key(model_label: str, *parts: str) -> str:
    version = get_version(model_label)
    joined = ":".join(parts)
    return f"{model_label}:v{version}:{joined}"
