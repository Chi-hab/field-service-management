from django.db.models.signals import post_delete, post_save
from django.dispatch import receiver

from apps.common.cache import bump_version

from .models import Part, PartCategory


@receiver([post_save, post_delete], sender=Part)
def _invalidate_part_cache(sender, **kwargs):
    bump_version("inventory.part")


@receiver([post_save, post_delete], sender=PartCategory)
def _invalidate_category_cache(sender, **kwargs):
    bump_version("inventory.partcategory")
