from decimal import Decimal, InvalidOperation
from random import randint

from django.contrib import messages
from django.contrib.auth import authenticate, get_user_model, login, logout
from django.contrib.auth.decorators import login_required, user_passes_test
from django.contrib.auth.password_validation import validate_password
from django.core.exceptions import ValidationError
from django.db import IntegrityError, transaction
from django.db.models import Count
from django.http import HttpResponseNotAllowed
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from django.views.decorators.http import require_POST

from .forms import CategoryForm, MemberRegistrationForm, PackageForm, PackageTypeForm, TrainerForm
from .models import Attendance, Booking, Category, Package, Packagetype, Paymenthistory, Signup, Trainer

User = get_user_model()


def staff_required(view_func):
    return user_passes_test(lambda user: user.is_authenticated and user.is_staff, login_url="admin_login")(view_func)


def _member_profile(user):
    # Signup used to be a ForeignKey in the original schema, so tolerate legacy duplicates.
    profile = Signup.objects.filter(user=user).order_by("id").first()
    if profile is None:
        profile = Signup.objects.create(user=user)
    return profile


def _valid_amount(raw):
    try:
        amount = Decimal(str(raw).replace(",", "").strip())
    except (InvalidOperation, TypeError, ValueError):
        raise ValidationError("Enter a valid payment amount.")
    if not amount.is_finite() or amount <= 0 or amount > Decimal("9999999.99"):
        raise ValidationError("Payment must be greater than zero and within the allowed range.")
    rounded = amount.quantize(Decimal("0.01"))
    if rounded <= 0:
        raise ValidationError("Payment must be at least ₹0.01.")
    return rounded


def _package_amount(package):
    if package is None:
        return Decimal("0.00")
    try:
        amount = Decimal(str(package.price).replace(",", "").strip())
        return amount if amount.is_finite() and amount > 0 else Decimal("0.00")
    except (InvalidOperation, TypeError, ValueError):
        return Decimal("0.00")


def index(request):
    if request.method == "POST" and "uname" in request.POST and "pwd" in request.POST:
        user = authenticate(request, username=request.POST.get("uname", "").strip(), password=request.POST.get("pwd", ""))
        if user and user.is_staff:
            login(request, user)
            messages.success(request, "Admin login successful.")
            return redirect("admin_home")
        messages.error(request, "Invalid administrator credentials.")
    packages = Package.objects.select_related("category", "packagename").order_by("id")[:6]
    return render(request, "index.html", {"package": packages})


def admin_login(request):
    if request.user.is_authenticated and request.user.is_staff:
        return redirect("admin_home")
    if request.method == "POST":
        user = authenticate(request, username=request.POST.get("username", "").strip(), password=request.POST.get("password", ""))
        if user and user.is_staff:
            login(request, user)
            messages.success(request, "Welcome back.")
            return redirect("admin_home")
        messages.error(request, "Invalid administrator credentials.")
    return render(request, "admin_login.html")


def registration(request):
    form = MemberRegistrationForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        data = form.cleaned_data
        try:
            with transaction.atomic():
                user = User.objects.create_user(
                    username=data["email"], email=data["email"], password=data["password"],
                    first_name=data["firstname"].strip(), last_name=data["secondname"].strip(),
                )
                Signup.objects.create(user=user, mobile=data["mobile"], address=data["address"])
            messages.success(request, "Your member account has been created. Please sign in.")
            return redirect("user_login")
        except IntegrityError:
            form.add_error("email", "An account with this email already exists.")
    elif request.method == "POST":
        for field, errors in form.errors.items():
            for error in errors:
                messages.error(request, f"{field}: {error}")
    return render(request, "registration.html", {"form": form})


def user_login(request):
    if request.user.is_authenticated:
        return redirect("index")
    if request.method == "POST":
        email = request.POST.get("email", "").strip().lower()
        user = authenticate(request, username=email, password=request.POST.get("password", ""))
        if user and not user.is_staff:
            login(request, user)
            messages.success(request, "Login successful.")
            return redirect("index")
        messages.error(request, "Invalid member credentials.")
    return render(request, "user_login.html")


@staff_required
def admin_home(request):
    today = timezone.localdate()
    bookings = Booking.objects.select_related("register__user", "package")
    today_attendance = Attendance.objects.filter(attendance_date=today).count()
    total_revenue = Decimal("0.00")
    for payment in Paymenthistory.objects.all().only("price"):
        try:
            total_revenue += Decimal(str(payment.price or "0").replace(",", "").strip())
        except (InvalidOperation, TypeError, ValueError):
            continue
    monthly_labels, monthly_revenue = [], []
    for offset in range(5, -1, -1):
        month = today.month - offset
        year = today.year
        while month <= 0:
            month += 12
            year -= 1
        month_total = Decimal("0.00")
        for payment in Paymenthistory.objects.filter(creationdate__year=year, creationdate__month=month).only("price"):
            try:
                month_total += Decimal(str(payment.price or "0").replace(",", "").strip())
            except (InvalidOperation, TypeError, ValueError):
                continue
        monthly_labels.append(f"{year}-{month:02d}")
        monthly_revenue.append(float(month_total))
    context = {
        "totalcategory": Category.objects.count(),
        "totalpackagetype": Packagetype.objects.count(),
        "totalpackage": Package.objects.count(),
        "totalbooking": bookings.count(),
        "New": bookings.filter(status=1),
        "Partial": bookings.filter(status=2),
        "Full": bookings.filter(status=3),
        "totalmembers": Signup.objects.count(),
        "totaltrainers": Trainer.objects.filter(is_active=True).count(),
        "today_attendance": today_attendance,
        "total_revenue": total_revenue,
        "monthly_labels": monthly_labels,
        "monthly_revenue": monthly_revenue,
        "recent_bookings": bookings[:8],
        "today": today,
    }
    return render(request, "admin/admin_home.html", context)


@require_POST
def Logout(request):
    logout(request)
    messages.success(request, "You have been signed out.")
    return redirect("index")


@require_POST
def user_logout(request):
    logout(request)
    messages.success(request, "You have been signed out.")
    return redirect("index")


@login_required(login_url="user_login")
def user_profile(request):
    profile = _member_profile(request.user)
    if request.method == "POST":
        first_name = request.POST.get("firstname", "").strip()
        last_name = request.POST.get("secondname", "").strip()
        mobile = request.POST.get("mobile", "").strip()
        address = request.POST.get("address", "").strip()
        if not first_name:
            messages.error(request, "First name is required.")
        elif len(mobile) > 15:
            messages.error(request, "Mobile number must be 15 characters or fewer.")
        else:
            request.user.first_name = first_name
            request.user.last_name = last_name
            request.user.save(update_fields=["first_name", "last_name"])
            profile.mobile = mobile
            profile.address = address
            profile.save(update_fields=["mobile", "address"])
            messages.success(request, "Profile updated successfully.")
            return redirect("user_profile")
    return render(request, "user_profile.html", {"data": profile})


@login_required(login_url="user_login")
def user_change_password(request):
    if request.method == "POST":
        current = request.POST.get("pwd3", "")
        new_password = request.POST.get("pwd2", "")
        confirm = request.POST.get("pwd1", "")
        if not request.user.check_password(current):
            messages.error(request, "Your current password is incorrect.")
        elif new_password != confirm:
            messages.error(request, "New password and confirmation do not match.")
        else:
            try:
                validate_password(new_password, request.user)
                request.user.set_password(new_password)
                request.user.save(update_fields=["password"])
                login(request, request.user)
                messages.success(request, "Password changed successfully.")
                return redirect("user_profile")
            except ValidationError as exc:
                for error in exc.messages:
                    messages.error(request, error)
    return render(request, "user_change_password.html")


@staff_required
def manageCategory(request):
    form = CategoryForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, "Category saved.")
        return redirect("manageCategory")
    elif request.method == "POST":
        messages.error(request, "Please correct the category details.")
    return render(request, "admin/manageCategory.html", {"category": Category.objects.all(), "form": form})


@staff_required
def editCategory(request, pid):
    category = get_object_or_404(Category, pk=pid)
    form = CategoryForm(request.POST or None, instance=category)
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, "Category updated.")
        return redirect("manageCategory")
    elif request.method == "POST":
        messages.error(request, "Please correct the category details.")
    return render(request, "admin/editCategory.html", {"category": category, "form": form})


@staff_required
@require_POST
def deleteCategory(request, pid):
    category = get_object_or_404(Category, pk=pid)
    if category.package_set.exists() or category.packagetype_set.exists():
        messages.error(request, "This category is in use. Move or remove its plans and package types before deleting it.")
    else:
        category.delete()
        messages.success(request, "Category deleted.")
    return redirect("manageCategory")


@staff_required
def reg_user(request):
    data = Signup.objects.select_related("user").order_by("-creationdate")
    return render(request, "admin/reg_user.html", {"data": data})


@staff_required
@require_POST
def delete_user(request, pid):
    profile = get_object_or_404(Signup, pk=pid)
    if profile.booking_set.exists():
        messages.error(request, "This member has booking history. Keep the account to preserve financial records.")
    elif profile.user_id:
        profile.user.delete()
        messages.success(request, "Member account deleted.")
    else:
        profile.delete()
        messages.success(request, "Member record deleted.")
    return redirect("reg_user")


@staff_required
def managePackageType(request):
    form = PackageTypeForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, "Package type saved.")
        return redirect("managePackageType")
    elif request.method == "POST":
        messages.error(request, "Please select a category and enter a package type.")
    return render(request, "admin/managePackageType.html", {"package": Packagetype.objects.select_related("category"), "category": Category.objects.all(), "form": form})


@staff_required
def editPackageType(request, pid):
    item = get_object_or_404(Packagetype, pk=pid)
    form = PackageTypeForm(request.POST or None, instance=item)
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, "Package type updated.")
        return redirect("managePackageType")
    elif request.method == "POST":
        messages.error(request, "Please correct the package type details.")
    return render(request, "admin/editPackageType.html", {"package": item, "category": Category.objects.all(), "form": form})


@staff_required
@require_POST
def deletePackageType(request, pid):
    item = get_object_or_404(Packagetype, pk=pid)
    if item.package_set.exists():
        messages.error(request, "This package type is used by one or more plans and cannot be deleted.")
    else:
        item.delete()
        messages.success(request, "Package type deleted.")
    return redirect("managePackageType")


@staff_required
def addPackage(request):
    form = PackageForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, "Membership package created.")
        return redirect("managePackage")
    elif request.method == "POST":
        messages.error(request, "Enter a valid package, duration and positive price.")
    return render(request, "admin/addPackage.html", {"form": form, "category": Category.objects.all(), "mypackage": Packagetype.objects.all()})


@staff_required
def managePackage(request):
    package = Package.objects.select_related("category", "packagename").all()
    return render(request, "admin/managePackage.html", {"package": package})


@login_required(login_url="user_login")
def booking_history(request):
    profile = _member_profile(request.user)
    data = Booking.objects.filter(register=profile).select_related("package", "package__category", "package__packagename")
    today_attendance = Attendance.objects.filter(member=profile, attendance_date=timezone.localdate()).first()
    return render(request, "booking_history.html", {"data": data, "today_attendance": today_attendance})


@staff_required
def new_booking(request):
    action = request.GET.get("action", "Total")
    data = Booking.objects.select_related("register__user", "package", "package__packagename")
    status_filter = {"New": 1, "Partial": 2, "Full": 3}
    if action in status_filter:
        data = data.filter(status=status_filter[action])
    return render(request, "admin/new_booking.html", {"data": data, "action": action})


@login_required(login_url="user_login")
def booking_detail(request, pid):
    booking = get_object_or_404(Booking.objects.select_related("register__user", "package"), pk=pid)
    if not request.user.is_staff:
        profile = _member_profile(request.user)
        if booking.register_id != profile.id:
            # Do not reveal whether another member's booking exists.
            from django.http import Http404
            raise Http404("Booking not found")
    if request.method == "POST":
        if not request.user.is_staff:
            return HttpResponseNotAllowed(["GET"])
        try:
            amount = _valid_amount(request.POST.get("price", ""))
            package_total = _package_amount(booking.package) if booking.package else Decimal("0.00")
            paid_before = Decimal("0.00")
            for payment in booking.paymenthistory_set.all().only("price"):
                try:
                    paid_before += Decimal(str(payment.price or "0").replace(",", "").strip())
                except (InvalidOperation, TypeError, ValueError):
                    continue
            if package_total <= 0:
                raise ValidationError("This package has no valid price. Update the package before recording payment.")
            if paid_before + amount > package_total:
                raise ValidationError(f"Payment exceeds the remaining balance of ₹{package_total - paid_before:.2f}.")
            total_paid = paid_before + amount
            status = 3 if total_paid >= package_total else 2
            with transaction.atomic():
                Paymenthistory.objects.create(user=booking.register, booking=booking, price=str(amount), status=status)
                booking.status = status
                booking.save(update_fields=["status"])
            messages.success(request, f"Payment of ₹{amount:.2f} recorded.")
            return redirect("booking_detail", pid=booking.pk)
        except ValidationError as exc:
            for error in exc.messages:
                messages.error(request, error)
    payment = booking.paymenthistory_set.all()
    paid_total = Decimal("0.00")
    for item in payment:
        try:
            paid_total += Decimal(str(item.price or "0").replace(",", "").strip())
        except (InvalidOperation, TypeError, ValueError):
            continue
    context = {"data": booking, "payment": payment, "paid_total": paid_total, "balance": max(_package_amount(booking.package) - paid_total, Decimal("0.00"))}
    if request.user.is_staff:
        return render(request, "admin/admin_booking_detail.html", context)
    return render(request, "user_booking_detail.html", context)


@staff_required
def editPackage(request, pid):
    package = get_object_or_404(Package, pk=pid)
    form = PackageForm(request.POST or None, instance=package)
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, "Membership package updated.")
        return redirect("managePackage")
    elif request.method == "POST":
        messages.error(request, "Enter a valid package, duration and positive price.")
    return render(request, "admin/editPackage.html", {"data": package, "category": Category.objects.all(), "mypackage": Packagetype.objects.all(), "form": form})


@staff_required
def load_subcategory(request):
    category_id = request.GET.get("category")
    subcategory = Packagetype.objects.filter(category_id=category_id).order_by("packagename")
    return render(request, "subcategory_dropdown_list_options.html", {"subcategory": subcategory})


@staff_required
@require_POST
def deletePackage(request, pid):
    package = get_object_or_404(Package, pk=pid)
    if package.booking_set.exists():
        messages.error(request, "This plan has booking history and cannot be deleted. Remove it from sale instead.")
    else:
        package.delete()
        messages.success(request, "Package deleted.")
    return redirect("managePackage")


@staff_required
@require_POST
def deleteBooking(request, pid):
    booking = get_object_or_404(Booking, pk=pid)
    if booking.paymenthistory_set.exists():
        messages.error(request, "This booking has payment records. Keep it to preserve the audit trail.")
    else:
        booking.delete()
        messages.success(request, "Booking deleted.")
    return redirect("new_booking")


@staff_required
def bookingReport(request):
    data = None
    if request.method == "POST":
        fromdate = request.POST.get("fromdate")
        todate = request.POST.get("todate")
        if fromdate and todate and fromdate <= todate:
            data = Booking.objects.filter(creationdate__date__range=(fromdate, todate)).select_related("register__user", "package")
        else:
            messages.error(request, "Enter a valid date range.")
    return render(request, "admin/bookingReport.html", {"data": data, "data2": data is not None})


@staff_required
def regReport(request):
    data = None
    if request.method == "POST":
        fromdate = request.POST.get("fromdate")
        todate = request.POST.get("todate")
        if fromdate and todate and fromdate <= todate:
            data = Signup.objects.filter(creationdate__date__range=(fromdate, todate)).select_related("user")
        else:
            messages.error(request, "Enter a valid date range.")
    return render(request, "admin/regReport.html", {"data": data, "data2": data is not None})


@staff_required
def changePassword(request):
    error = ""
    if request.method == "POST":
        old = request.POST.get("oldpassword", "")
        new = request.POST.get("newpassword", "")
        confirm = request.POST.get("confirmpassword", "")
        if not request.user.check_password(old):
            error = "not"
            messages.error(request, "Current password is incorrect.")
        elif new != confirm:
            error = "yes"
            messages.error(request, "New password and confirmation do not match.")
        else:
            try:
                validate_password(new, request.user)
                request.user.set_password(new)
                request.user.save(update_fields=["password"])
                login(request, request.user)
                messages.success(request, "Password changed successfully.")
                return redirect("admin_home")
            except ValidationError as exc:
                error = "yes"
                for message in exc.messages:
                    messages.error(request, message)
    return render(request, "admin/changePassword.html", {"error": error})


def random_with_N_digits(n):
    return randint(10 ** (n - 1), (10 ** n) - 1)


@login_required(login_url="user_login")
@require_POST
def apply_booking(request, pid):
    package = get_object_or_404(Package, pk=pid)
    if _package_amount(package) <= 0:
        messages.error(request, "This membership plan is currently unavailable.")
        return redirect("index")
    profile = _member_profile(request.user)
    # Avoid accidental duplicate applications for the same plan while an earlier booking is unpaid/partial.
    existing = Booking.objects.filter(register=profile, package=package, status__in=[1, 2]).first()
    if existing:
        messages.info(request, "You already have a pending booking for this plan.")
        return redirect("booking_history")
    Booking.objects.create(package=package, register=profile, bookingnumber=str(random_with_N_digits(10)))
    messages.success(request, "Membership request submitted. The gym team will confirm it shortly.")
    return redirect("booking_history")


@staff_required
def trainer_list(request):
    form = TrainerForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, "Trainer added.")
        return redirect("trainer_list")
    elif request.method == "POST":
        messages.error(request, "Please enter valid trainer details.")
    return render(request, "admin/trainers.html", {"trainers": Trainer.objects.all(), "form": form})


@staff_required
@require_POST
def trainer_delete(request, pid):
    get_object_or_404(Trainer, pk=pid).delete()
    messages.success(request, "Trainer removed.")
    return redirect("trainer_list")


@login_required(login_url="user_login")
@require_POST
def member_checkin(request):
    profile = _member_profile(request.user)
    today = timezone.localdate()
    record, created = Attendance.objects.get_or_create(member=profile, attendance_date=today)
    if not created:
        messages.info(request, "Today's attendance is already recorded.")
    else:
        messages.success(request, "Your check-in has been recorded.")
    return redirect("booking_history")


@login_required(login_url="user_login")
@require_POST
def member_checkout(request):
    profile = _member_profile(request.user)
    record = Attendance.objects.filter(member=profile, attendance_date=timezone.localdate()).first()
    if not record:
        messages.error(request, "Check in before checking out.")
    elif record.check_out:
        messages.info(request, "You have already checked out today.")
    else:
        record.check_out = timezone.now()
        record.save(update_fields=["check_out"])
        messages.success(request, "Your check-out has been recorded.")
    return redirect("booking_history")


@staff_required
def attendance_list(request):
    date_value = request.GET.get("date") or timezone.localdate().isoformat()
    records = Attendance.objects.filter(attendance_date=date_value).select_related("member__user")
    return render(request, "admin/attendance.html", {"records": records, "selected_date": date_value})
