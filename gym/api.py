from rest_framework import permissions, viewsets
from rest_framework.exceptions import ValidationError
from .models import Attendance, Booking, Category, Package
from .serializers import AttendanceSerializer, BookingSerializer, CategorySerializer, PackageSerializer
from .views import _member_profile, _package_amount, random_with_N_digits


class IsStaffOrReadOnly(permissions.BasePermission):
    def has_permission(self, request, view):
        if request.method in permissions.SAFE_METHODS:
            return True

        return bool(
            request.user
            and request.user.is_authenticated
            and request.user.is_staff
        )


class CategoryViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = Category.objects.all()
    serializer_class = CategorySerializer
    permission_classes = [permissions.AllowAny]


class PackageViewSet(viewsets.ModelViewSet):
    queryset = Package.objects.select_related("category", "packagename").all()
    serializer_class = PackageSerializer
    permission_classes = [IsStaffOrReadOnly]

    def perform_destroy(self, instance):
        if instance.booking_set.exists():
            raise ValidationError("A plan with booking history cannot be deleted.")
        instance.delete()


class BookingViewSet(viewsets.ModelViewSet):
    serializer_class = BookingSerializer
    permission_classes = [permissions.IsAuthenticated]
    # Members may list, view and create bookings; updates/deletes stay in staff workflows.
    http_method_names = ["get", "post", "head", "options"]

    def get_queryset(self):
        queryset = Booking.objects.select_related("register__user", "package")
        if self.request.user.is_staff:
            return queryset
        return queryset.filter(register__user=self.request.user)

    def perform_create(self, serializer):
        profile = _member_profile(self.request.user)
        package = serializer.validated_data["package"]
        if _package_amount(package) <= 0:
            raise ValidationError({"package": "This membership plan is unavailable."})
        if Booking.objects.filter(register=profile, package=package, status__in=[1, 2]).exists():
            raise ValidationError({"package": "You already have a pending booking for this plan."})
        serializer.save(register=profile, bookingnumber=str(random_with_N_digits(10)), status=1)


class AttendanceViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = Attendance.objects.select_related("member__user").all()
    serializer_class = AttendanceSerializer
    permission_classes = [permissions.IsAdminUser]
