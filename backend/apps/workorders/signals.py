from django.db.models.signals import post_delete, post_save
from django.dispatch import receiver

from apps.common.cache import bump_version

from .models import Attachment, PartUsage, Task, WorkOrder, WorkOrderAssignment


@receiver([post_save, post_delete], sender=WorkOrder)
def _wo_changed(sender, **kwargs):
    bump_version("workorders.workorder")


@receiver([post_save, post_delete], sender=WorkOrderAssignment)
@receiver([post_save, post_delete], sender=Task)
@receiver([post_save, post_delete], sender=PartUsage)
@receiver([post_save, post_delete], sender=Attachment)
def _child_changed(sender, **kwargs):
    # Child model mutations implicitly invalidate parent WO list/detail cache.
    bump_version("workorders.workorder")
