from __future__ import annotations

from rest_framework import serializers

from .models import Customer, ServiceLocation


class ServiceLocationSerializer(serializers.ModelSerializer):
    id = serializers.UUIDField(required=False)

    class Meta:
        model = ServiceLocation
        fields = (
            "id",
            "label",
            "address_line1",
            "address_line2",
            "city",
            "region",
            "postal_code",
            "country",
            "lat",
            "lng",
            "notes",
        )


class CustomerSerializer(serializers.ModelSerializer):
    """Writable nested — creates/updates child ``locations`` atomically."""

    locations = ServiceLocationSerializer(many=True, required=False)

    class Meta:
        model = Customer
        fields = (
            "id",
            "name",
            "type",
            "primary_contact",
            "billing_email",
            "tax_id",
            "notes",
            "locations",
            "created_at",
            "updated_at",
        )
        read_only_fields = ("id", "created_at", "updated_at")

    def create(self, validated_data):
        locations_data = validated_data.pop("locations", [])
        customer = Customer.objects.create(**validated_data)
        for loc in locations_data:
            loc.pop("id", None)
            ServiceLocation.objects.create(customer=customer, **loc)
        return customer

    def update(self, instance, validated_data):
        locations_data = validated_data.pop("locations", None)
        for attr, value in validated_data.items():
            setattr(instance, attr, value)
        instance.save()

        if locations_data is not None:
            existing = {str(loc.id): loc for loc in instance.locations.all()}
            seen_ids: set[str] = set()
            for loc in locations_data:
                loc_id = str(loc.pop("id")) if loc.get("id") else None
                if loc_id and loc_id in existing:
                    target = existing[loc_id]
                    for attr, value in loc.items():
                        setattr(target, attr, value)
                    target.save()
                    seen_ids.add(loc_id)
                else:
                    ServiceLocation.objects.create(customer=instance, **loc)
            # delete locations not referenced in payload
            for loc_id, loc in existing.items():
                if loc_id not in seen_ids:
                    loc.delete()
        return instance
