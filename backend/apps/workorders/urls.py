from rest_framework.routers import DefaultRouter

from .views import AttachmentViewSet, PartUsageViewSet, TimeEntryViewSet, WorkOrderViewSet

router = DefaultRouter()
router.register(r"workorders", WorkOrderViewSet, basename="workorder")
router.register(r"workorder-attachments", AttachmentViewSet, basename="wo-attachment")
router.register(r"time-entries", TimeEntryViewSet, basename="timeentry")
router.register(r"part-usages", PartUsageViewSet, basename="partusage")

urlpatterns = router.urls
