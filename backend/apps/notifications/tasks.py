"""Celery tasks.

- ``send_notification`` delivers a queued notification.
- ``scan_sla_breaches`` runs periodically (via Celery beat) to flag overdue WOs.
- ``geocode_location`` is a stub you can wire up to a real provider.
"""
from __future__ import annotations

import logging

from celery import shared_task
from django.core.mail import send_mail
from django.utils import timezone

from .models import Notification

logger = logging.getLogger(__name__)


@shared_task(bind=True, max_retries=3, default_retry_delay=60)
def send_notification(self, notification_id: str) -> None:
    notification = Notification.objects.select_related("recipient").get(pk=notification_id)
    try:
        if notification.channel == Notification.Channel.EMAIL:
            send_mail(
                subject=notification.subject,
                message=notification.body,
                from_email=None,
                recipient_list=[notification.recipient.email],
                fail_silently=False,
            )
        # SMS / PUSH integrations would dispatch here.
        notification.status = Notification.Status.SENT
        notification.sent_at = timezone.now()
        notification.error = ""
    except Exception as exc:  # noqa: BLE001
        notification.status = Notification.Status.FAILED
        notification.error = str(exc)
        notification.attempts += 1
        notification.save(update_fields=["status", "error", "attempts", "updated_at"])
        raise self.retry(exc=exc) from exc
    notification.save()


@shared_task
def scan_sla_breaches() -> int:
    """Flag work orders whose SLA is overdue and not yet completed."""
    from apps.workorders.models import WorkOrder, WorkOrderStatus

    now = timezone.now()
    qs = WorkOrder.objects.filter(
        sla_due_at__lt=now,
        sla_breached=False,
    ).exclude(status__in=[WorkOrderStatus.COMPLETED, WorkOrderStatus.CANCELLED])
    updated = qs.update(sla_breached=True)
    if updated:
        logger.warning("SLA breach scanner flagged %d work orders", updated)
    return updated


@shared_task
def geocode_location(location_id: str) -> None:
    """Stub — plug in your provider of choice (Google, Mapbox, Nominatim)."""
    from apps.customers.models import ServiceLocation

    try:
        loc = ServiceLocation.objects.get(pk=location_id)
    except ServiceLocation.DoesNotExist:
        return
    if loc.lat and loc.lng:
        return
    # For now, no-op. Real impl would call an external API and update lat/lng.
    logger.info("geocode_location called for %s (noop)", location_id)
