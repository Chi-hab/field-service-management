from rest_framework.routers import DefaultRouter

from .views import SkillViewSet, TechnicianViewSet, UserViewSet

router = DefaultRouter()
router.register(r"users", UserViewSet, basename="user")
router.register(r"skills", SkillViewSet, basename="skill")
router.register(r"technicians", TechnicianViewSet, basename="technician")

urlpatterns = router.urls
