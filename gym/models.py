from django.conf import settings
from django.db import models
from django.utils import timezone


class Category(models.Model):
    categoryname = models.CharField(max_length=200, null=True)
    status = models.CharField(max_length=300, null=True)
    creationdate = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.categoryname or f"Category #{self.pk}"


class Packagetype(models.Model):
    category = models.ForeignKey(Category, on_delete=models.CASCADE, null=True)
    packagename = models.CharField(max_length=200, null=True)
    creationdate = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.packagename or f"Package type #{self.pk}"


class Signup(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, null=True)
    mobile = models.CharField(max_length=15, null=True)
    state = models.CharField(max_length=150, null=True)
    city = models.CharField(max_length=150, null=True)
    address = models.CharField(max_length=200, null=True)
    creationdate = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        if not self.user:
            return f"Member #{self.pk}"
        return self.user.get_full_name() or self.user.username


class Package(models.Model):
    category = models.ForeignKey(Category, on_delete=models.CASCADE, null=True)
    packagename = models.ForeignKey(Packagetype, on_delete=models.CASCADE, null=True)
    titlename = models.CharField(max_length=200, null=True)
    packageduration = models.CharField(max_length=50, null=True)
    # Kept as text for compatibility with the original database; writes are decimal-validated.
    price = models.CharField(max_length=200, null=True)
    description = models.CharField(max_length=200, null=True)
    creationdate = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.titlename or f"Package #{self.pk}"


STATUS = ((1, "Not Updated Yet"), (2, "Partial Payment"), (3, "Full Payment"))


class Booking(models.Model):
    package = models.ForeignKey(Package, on_delete=models.CASCADE, null=True, blank=True)
    register = models.ForeignKey(Signup, on_delete=models.CASCADE, null=True, blank=True)
    bookingnumber = models.CharField(max_length=100, null=True, blank=True)
    status = models.IntegerField(choices=STATUS, default=1)
    creationdate = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.bookingnumber or f"Booking #{self.pk}"


class Paymenthistory(models.Model):
    user = models.ForeignKey(Signup, on_delete=models.CASCADE, null=True, blank=True)
    booking = models.ForeignKey(Booking, on_delete=models.CASCADE, null=True, blank=True)
    # Kept as text for compatibility with the original database; all writes are decimal-validated.
    price = models.CharField(max_length=100, null=True, blank=True)
    status = models.IntegerField(choices=STATUS, default=1)
    creationdate = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Payment for {self.booking_id}: {self.price}"


class Trainer(models.Model):
    name = models.CharField(max_length=120)
    email = models.EmailField(blank=True)
    phone = models.CharField(max_length=15, blank=True)
    specialization = models.CharField(max_length=120, blank=True)
    is_active = models.BooleanField(default=True)
    joined_on = models.DateField(default=timezone.localdate)

    class Meta:
        ordering = ["name"]

    def __str__(self):
        return self.name


class Attendance(models.Model):
    member = models.ForeignKey(Signup, on_delete=models.CASCADE, related_name="attendance_records")
    attendance_date = models.DateField(default=timezone.localdate)
    check_in = models.DateTimeField(default=timezone.now)
    check_out = models.DateTimeField(null=True, blank=True)
    notes = models.CharField(max_length=250, blank=True)

    class Meta:
        ordering = ["-attendance_date", "-check_in"]
        constraints = [
            models.UniqueConstraint(fields=["member", "attendance_date"], name="one_attendance_per_member_per_day")
        ]

    def __str__(self):
        return f"{self.member} - {self.attendance_date}"
