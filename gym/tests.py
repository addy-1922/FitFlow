from decimal import Decimal
from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse
from django.utils import timezone
from rest_framework.test import APIClient
from .models import Attendance, Booking, Category, Package, Packagetype, Paymenthistory, Signup

User = get_user_model()


class GymSecurityAndWorkflowTests(TestCase):
    def setUp(self):
        self.admin = User.objects.create_user(username="admin@example.com", password="StrongAdminPass123!", is_staff=True)
        self.member = User.objects.create_user(username="member@example.com", email="member@example.com", password="StrongMemberPass123!")
        self.other_member = User.objects.create_user(username="other@example.com", email="other@example.com", password="StrongOtherPass123!")
        self.profile = Signup.objects.create(user=self.member, mobile="9876543210")
        self.other_profile = Signup.objects.create(user=self.other_member)
        self.category = Category.objects.create(categoryname="Strength")
        self.package_type = Packagetype.objects.create(category=self.category, packagename="Monthly")
        self.package = Package.objects.create(category=self.category, packagename=self.package_type, titlename="Strength Monthly", packageduration="1 month", price="1500.00", description="Gym access")
        self.booking = Booking.objects.create(package=self.package, register=self.profile, bookingnumber="1234567890")

    def test_member_cannot_open_admin_dashboard(self):
        self.client.force_login(self.member)
        response = self.client.get(reverse("admin_home"))
        self.assertEqual(response.status_code, 302)
        self.assertIn(reverse("admin_login"), response.url)

    def test_member_cannot_view_another_members_booking(self):
        other_booking = Booking.objects.create(package=self.package, register=self.other_profile, bookingnumber="1234567891")
        self.client.force_login(self.member)
        response = self.client.get(reverse("booking_detail", args=[other_booking.pk]))
        self.assertEqual(response.status_code, 404)

    def test_booking_application_requires_post(self):
        self.client.force_login(self.member)
        response = self.client.get(reverse("apply_booking", args=[self.package.pk]))
        self.assertEqual(response.status_code, 405)

    def test_member_can_apply_for_a_plan_with_post(self):
        other_package = Package.objects.create(category=self.category, packagename=self.package_type, titlename="Annual", packageduration="12 months", price="12000.00")
        self.client.force_login(self.member)
        response = self.client.post(reverse("apply_booking", args=[other_package.pk]))
        self.assertEqual(response.status_code, 302)
        self.assertTrue(Booking.objects.filter(register=self.profile, package=other_package).exists())

    def test_only_staff_can_record_payments_and_overpayment_is_rejected(self):
        self.client.force_login(self.admin)
        response = self.client.post(reverse("booking_detail", args=[self.booking.pk]), {"price": "1600"})
        self.assertEqual(response.status_code, 200)
        self.assertEqual(Paymenthistory.objects.filter(booking=self.booking).count(), 0)

    def test_partial_payment_updates_booking_status(self):
        self.client.force_login(self.admin)
        response = self.client.post(reverse("booking_detail", args=[self.booking.pk]), {"price": "500.00"})
        self.assertEqual(response.status_code, 302)
        self.booking.refresh_from_db()
        self.assertEqual(self.booking.status, 2)
        self.assertEqual(Paymenthistory.objects.filter(booking=self.booking).count(), 1)

    def test_full_payment_updates_booking_status(self):
        self.client.force_login(self.admin)
        self.client.post(reverse("booking_detail", args=[self.booking.pk]), {"price": "1500.00"})
        self.booking.refresh_from_db()
        self.assertEqual(self.booking.status, 3)

    def test_member_checkin_is_idempotent_for_the_day(self):
        self.client.force_login(self.member)
        self.client.post(reverse("member_checkin"))
        self.client.post(reverse("member_checkin"))
        self.assertEqual(Attendance.objects.filter(member=self.profile, attendance_date=timezone.localdate()).count(), 1)

    def test_package_api_is_public_read_only(self):
        response = self.client.get("/api/packages/")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.json()["results"]), 1)

    def test_member_api_booking_list_is_scoped_to_current_member(self):
        client = APIClient()
        client.force_authenticate(user=self.member)
        response = client.get("/api/bookings/")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.data["results"]), 1)
        self.assertEqual(response.data["results"][0]["id"], self.booking.pk)
