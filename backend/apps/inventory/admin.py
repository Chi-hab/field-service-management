from django.contrib import admin

from .models import Part, PartCategory


@admin.register(PartCategory)
class PartCategoryAdmin(admin.ModelAdmin):
    list_display = ("name", "created_at")
    search_fields = ("name",)


@admin.register(Part)
class PartAdmin(admin.ModelAdmin):
    list_display = ("sku", "name", "category", "unit_price", "on_hand_qty", "is_active")
    list_filter = ("category", "is_active")
    search_fields = ("sku", "name")
