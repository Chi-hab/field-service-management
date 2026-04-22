from django.db.models.signals import post_delete, post_save
from django.dispatch import receiver

from apps.common.cache import bump_version

from .models import Customer, ServiceLocation


@receiver([post_save, post_delete], sender=Customer)
def _invalidate_customer_cache(sender, **kwargs):
    bump_version("customers.customer")


@receiver([post_save, post_delete], sender=ServiceLocation)
def _invalidate_location_cache(sender, **kwargs):
    bump_version("customers.servicelocation")
    bump_version("customers.customer")
