from django.contrib import admin

from .models import Customer, ServiceLocation


class ServiceLocationInline(admin.TabularInline):
    model = ServiceLocation
    extra = 0


@admin.register(Customer)
class CustomerAdmin(admin.ModelAdmin):
    list_display = ("name", "type", "billing_email", "created_at")
    list_filter = ("type",)
    search_fields = ("name", "billing_email")
    inlines = [ServiceLocationInline]


@admin.register(ServiceLocation)
class ServiceLocationAdmin(admin.ModelAdmin):
    list_display = ("label", "customer", "city", "country")
    search_fields = ("label", "city", "postal_code", "customer__name")
