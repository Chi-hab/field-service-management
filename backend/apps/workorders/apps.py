from django.apps import AppConfig


class WorkOrdersConfig(AppConfig):
    name = "apps.workorders"
    default_auto_field = "django.db.models.BigAutoField"

    def ready(self) -> None:
        from . import signals  # noqa: F401
