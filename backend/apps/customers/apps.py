from django.apps import AppConfig


class CustomersConfig(AppConfig):
    name = "apps.customers"
    default_auto_field = "django.db.models.BigAutoField"

    def ready(self) -> None:
        from . import signals  # noqa: F401
