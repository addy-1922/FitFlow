from django.contrib import admin
from .models import Attendance, Booking, Category, Package, Packagetype, Paymenthistory, Signup, Trainer


@admin.register(Attendance)
class AttendanceAdmin(admin.ModelAdmin):
    list_display = ("member", "attendance_date", "check_in", "check_out")
    list_filter = ("attendance_date",)
    search_fields = ("member__user__first_name", "member__user__last_name", "member__user__email")


@admin.register(Trainer)
class TrainerAdmin(admin.ModelAdmin):
    list_display = ("name", "specialization", "phone", "is_active")
    list_filter = ("is_active", "specialization")
    search_fields = ("name", "email", "phone")


@admin.register(Packagetype)
class PackagetypeAdmin(admin.ModelAdmin):
    list_display = ("packagename", "category", "creationdate")
    search_fields = ("packagename", "category__categoryname")


@admin.register(Booking)
class BookingAdmin(admin.ModelAdmin):
    list_display = ("bookingnumber", "register", "package", "status", "creationdate")
    list_filter = ("status", "creationdate")
    search_fields = ("bookingnumber", "register__user__email", "register__user__first_name")


@admin.register(Paymenthistory)
class PaymenthistoryAdmin(admin.ModelAdmin):
    list_display = ("booking", "user", "price", "status", "creationdate")
    list_filter = ("status", "creationdate")


admin.site.register(Category)
admin.site.register(Package)
admin.site.register(Signup)
