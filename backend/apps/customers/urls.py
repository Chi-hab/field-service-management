from rest_framework.routers import DefaultRouter

from .views import CustomerViewSet, ServiceLocationViewSet

router = DefaultRouter()
router.register(r"customers", CustomerViewSet, basename="customer")
router.register(r"service-locations", ServiceLocationViewSet, basename="servicelocation")

urlpatterns = router.urls
