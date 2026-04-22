"""Cache invalidation signals for accounts models."""
from __future__ import annotations

from django.db.models.signals import post_delete, post_save
from django.dispatch import receiver

from apps.common.cache import bump_version

from .models import Skill, Technician, User


@receiver([post_save, post_delete], sender=User)
def _invalidate_user_cache(sender, **kwargs):
    bump_version("accounts.user")


@receiver([post_save, post_delete], sender=Technician)
def _invalidate_technician_cache(sender, **kwargs):
    bump_version("accounts.technician")


@receiver([post_save, post_delete], sender=Skill)
def _invalidate_skill_cache(sender, **kwargs):
    bump_version("accounts.skill")
