from rest_framework.routers import DefaultRouter
from .api import AttendanceViewSet, BookingViewSet, CategoryViewSet, PackageViewSet

router = DefaultRouter()
router.register("categories", CategoryViewSet, basename="api-category")
router.register("packages", PackageViewSet, basename="api-package")
router.register("bookings", BookingViewSet, basename="api-booking")
router.register("attendance", AttendanceViewSet, basename="api-attendance")

urlpatterns = router.urls
