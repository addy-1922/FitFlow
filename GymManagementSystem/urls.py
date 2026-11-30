from django.contrib import admin
from django.urls import include, path
from django.conf import settings
from django.conf.urls.static import static
from gym import views

urlpatterns = [
    path("django-admin/", admin.site.urls),
    path("", views.index, name="index"),
    path("admin-login/", views.admin_login, name="admin_login"),
    path("admin_home/", views.admin_home, name="admin_home"),
    path("logout/", views.Logout, name="logout"),
    path("user_logout/", views.user_logout, name="user_logout"),
    path("user_profile/", views.user_profile, name="user_profile"),
    path("user_change_password/", views.user_change_password, name="user_change_password"),
    path("booking_history/", views.booking_history, name="booking_history"),
    path("manageCategory/", views.manageCategory, name="manageCategory"),
    path("editCategory/<int:pid>/", views.editCategory, name="editCategory"),
    path("deleteCategory/<int:pid>/", views.deleteCategory, name="deleteCategory"),
    path("managePackageType/", views.managePackageType, name="managePackageType"),
    path("editPackageType/<int:pid>/", views.editPackageType, name="editPackageType"),
    path("deletePackageType/<int:pid>/", views.deletePackageType, name="deletePackageType"),
    path("reg_user/", views.reg_user, name="reg_user"),
    path("delete_user/<int:pid>/", views.delete_user, name="delete_user"),
    path("deleteBooking/<int:pid>/", views.deleteBooking, name="deleteBooking"),
    path("addPackage/", views.addPackage, name="addPackage"),
    path("managePackage/", views.managePackage, name="managePackage"),
    path("deletePackage/<int:pid>/", views.deletePackage, name="deletePackage"),
    path("new_booking/", views.new_booking, name="new_booking"),
    path("bookingReport/", views.bookingReport, name="bookingReport"),
    path("regReport/", views.regReport, name="regReport"),
    path("changePassword/", views.changePassword, name="changePassword"),
    path("editPackage/<int:pid>/", views.editPackage, name="editPackage"),
    path("registration/", views.registration, name="registration"),
    path("user_login/", views.user_login, name="user_login"),
    path("apply-booking/<int:pid>/", views.apply_booking, name="apply_booking"),
    path("booking_detail/<int:pid>/", views.booking_detail, name="booking_detail"),
    path("trainers/", views.trainer_list, name="trainer_list"),
    path("trainers/<int:pid>/delete/", views.trainer_delete, name="trainer_delete"),
    path("attendance/", views.attendance_list, name="attendance_list"),
    path("attendance/check-in/", views.member_checkin, name="member_checkin"),
    path("attendance/check-out/", views.member_checkout, name="member_checkout"),
    path("load_subcategory/", views.load_subcategory, name="load_subcategory"),
    path("api/", include("gym.api_urls")),
    path("api-auth/", include("rest_framework.urls")),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
