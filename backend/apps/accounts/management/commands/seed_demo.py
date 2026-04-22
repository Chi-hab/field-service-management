"""Create a minimal but useful demo dataset.

Run: ``python manage.py seed_demo``

Idempotent — re-running will only create missing objects.
"""
from __future__ import annotations

from datetime import timedelta

from django.core.management.base import BaseCommand
from django.db import transaction
from django.utils import timezone

from apps.accounts.constants import Role
from apps.accounts.models import Skill, Technician, User
from apps.customers.models import Customer, CustomerType, ServiceLocation
from apps.inventory.models import Part, PartCategory
from apps.workorders.models import (
    AssignmentRole,
    PartUsage,
    Task,
    WorkOrder,
    WorkOrderAssignment,
    WorkOrderPriority,
    WorkOrderStatus,
)

DEMO_PASSWORD = "demo1234"  # noqa: S105 — local demo-only credential


class Command(BaseCommand):
    help = "Seed demo accounts, customers, parts, and a few work orders."

    @transaction.atomic
    def handle(self, *args, **options):
        admin, _ = self._ensure_user("admin@example.com", Role.ADMIN, is_staff=True, is_superuser=True)
        dispatcher, _ = self._ensure_user("dispatcher@example.com", Role.DISPATCHER)
        tech_user, _ = self._ensure_user("tech@example.com", Role.TECHNICIAN)
        customer_user, _ = self._ensure_user("customer@example.com", Role.CUSTOMER)

        hvac, _ = Skill.objects.get_or_create(name="HVAC")
        electrical, _ = Skill.objects.get_or_create(name="Electrical")

        tech, _ = Technician.objects.get_or_create(
            user=tech_user,
            defaults={"employee_code": "T-0001", "hourly_rate": 65},
        )
        tech.skills.set([hvac, electrical])

        acme, _ = Customer.objects.get_or_create(
            name="Acme Industries",
            defaults={
                "type": CustomerType.BUSINESS,
                "primary_contact": customer_user,
                "billing_email": "billing@acme.example.com",
            },
        )
        hq, _ = ServiceLocation.objects.get_or_create(
            customer=acme,
            label="HQ",
            defaults={
                "address_line1": "1 Acme Way",
                "city": "San Francisco",
                "region": "CA",
                "postal_code": "94107",
                "country": "US",
                "lat": 37.7749,
                "lng": -122.4194,
            },
        )

        cat, _ = PartCategory.objects.get_or_create(name="HVAC parts")
        Part.objects.get_or_create(
            sku="CMP-001",
            defaults={"name": "Compressor", "category": cat, "unit_price": 450, "on_hand_qty": 3},
        )
        filter_part, _ = Part.objects.get_or_create(
            sku="FLT-010",
            defaults={"name": "Air filter", "category": cat, "unit_price": 25, "on_hand_qty": 40},
        )

        if not WorkOrder.objects.filter(customer=acme).exists():
            wo = WorkOrder.objects.create(
                customer=acme,
                location=hq,
                created_by=dispatcher,
                status=WorkOrderStatus.SCHEDULED,
                priority=WorkOrderPriority.HIGH,
                category="HVAC maintenance",
                description="Quarterly HVAC inspection and filter replacement.",
                scheduled_start=timezone.now() + timedelta(days=1),
                scheduled_end=timezone.now() + timedelta(days=1, hours=3),
                sla_due_at=timezone.now() + timedelta(days=2),
            )
            WorkOrderAssignment.objects.create(workorder=wo, technician=tech, role=AssignmentRole.LEAD)
            Task.objects.create(workorder=wo, order=1, title="Inspect rooftop unit")
            Task.objects.create(workorder=wo, order=2, title="Replace air filters")
            Task.objects.create(workorder=wo, order=3, title="Verify thermostat calibration")
            PartUsage.objects.create(
                workorder=wo, part=filter_part, quantity=4, unit_price=filter_part.unit_price
            )

        self.stdout.write(self.style.SUCCESS("Seed complete."))
        self.stdout.write("Demo credentials (password: demo1234):")
        for u in [admin, dispatcher, tech_user, customer_user]:
            self.stdout.write(f"  {u.role:<10} {u.email}")

    @staticmethod
    def _ensure_user(email: str, role: str, **extra) -> tuple[User, bool]:
        user, created = User.objects.get_or_create(
            email=email,
            defaults={"username": email, "role": role, **extra},
        )
        if created:
            user.set_password(DEMO_PASSWORD)
            user.save()
        else:
            # keep demo password in sync
            user.set_password(DEMO_PASSWORD)
            user.save(update_fields=["password"])
        return user, created
