from django.utils.decorators import method_decorator
from django.views.decorators.cache import cache_page
from django.views.decorators.vary import vary_on_headers
from rest_framework import viewsets
from rest_framework.permissions import IsAuthenticated

from apps.common.permissions import IsAdminOrReadOnly

from .models import Part, PartCategory
from .serializers import PartCategorySerializer, PartSerializer


@method_decorator(vary_on_headers("Authorization"), name="list")
@method_decorator(cache_page(60), name="list")
class PartCategoryViewSet(viewsets.ModelViewSet):
    queryset = PartCategory.objects.all().order_by("name")
    serializer_class = PartCategorySerializer
    permission_classes = (IsAuthenticated, IsAdminOrReadOnly)
    search_fields = ("name",)
    ordering_fields = ("name", "created_at")
    throttle_scope = "read"


@method_decorator(vary_on_headers("Authorization"), name="list")
@method_decorator(cache_page(60), name="list")
class PartViewSet(viewsets.ModelViewSet):
    queryset = Part.objects.select_related("category").order_by("sku")
    serializer_class = PartSerializer
    permission_classes = (IsAuthenticated, IsAdminOrReadOnly)
    filterset_fields = {"category": ["exact"], "is_active": ["exact"]}
    search_fields = ("sku", "name")
    ordering_fields = ("sku", "unit_price", "on_hand_qty", "created_at")
    throttle_scope = "read"
