from django.db import models


class Role(models.TextChoices):
    ADMIN = "ADMIN", "Admin"
    DISPATCHER = "DISPATCHER", "Dispatcher"
    TECHNICIAN = "TECHNICIAN", "Technician"
    CUSTOMER = "CUSTOMER", "Customer"
