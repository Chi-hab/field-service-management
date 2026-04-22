from rest_framework.routers import DefaultRouter

from .views import PartCategoryViewSet, PartViewSet

router = DefaultRouter()
router.register(r"part-categories", PartCategoryViewSet, basename="partcategory")
router.register(r"parts", PartViewSet, basename="part")

urlpatterns = router.urls
