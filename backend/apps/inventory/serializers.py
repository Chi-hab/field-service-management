from rest_framework import serializers

from .models import Part, PartCategory


class PartCategorySerializer(serializers.ModelSerializer):
    class Meta:
        model = PartCategory
        fields = ("id", "name", "description", "created_at", "updated_at")
        read_only_fields = ("id", "created_at", "updated_at")


class PartSerializer(serializers.ModelSerializer):
    category_name = serializers.CharField(source="category.name", read_only=True)

    class Meta:
        model = Part
        fields = (
            "id",
            "sku",
            "name",
            "category",
            "category_name",
            "unit_price",
            "cost",
            "on_hand_qty",
            "reorder_level",
            "is_active",
            "created_at",
            "updated_at",
        )
        read_only_fields = ("id", "created_at", "updated_at", "category_name")
