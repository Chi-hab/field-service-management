import django_filters as df

from .models import WorkOrder


class WorkOrderFilter(df.FilterSet):
    status = df.MultipleChoiceFilter(choices=WorkOrder._meta.get_field("status").choices)
    priority = df.MultipleChoiceFilter(choices=WorkOrder._meta.get_field("priority").choices)
    customer = df.UUIDFilter(field_name="customer_id")
    technician = df.UUIDFilter(field_name="assignments__technician_id")
    scheduled_start__gte = df.IsoDateTimeFilter(field_name="scheduled_start", lookup_expr="gte")
    scheduled_start__lte = df.IsoDateTimeFilter(field_name="scheduled_start", lookup_expr="lte")
    sla_breached = df.BooleanFilter(field_name="sla_breached")

    class Meta:
        model = WorkOrder
        fields = [
            "status",
            "priority",
            "customer",
            "technician",
            "scheduled_start__gte",
            "scheduled_start__lte",
            "sla_breached",
        ]
