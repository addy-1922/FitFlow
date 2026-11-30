from django import forms
from django.contrib.auth import get_user_model
from django.contrib.auth.password_validation import validate_password
from django.core.validators import RegexValidator
from django.utils import timezone
from .models import Attendance, Booking, Category, Package, Packagetype, Signup, Trainer

User = get_user_model()


class MemberRegistrationForm(forms.Form):
    firstname = forms.CharField(max_length=150)
    secondname = forms.CharField(max_length=150, required=False)
    email = forms.EmailField()
    password = forms.CharField(widget=forms.PasswordInput, min_length=8)
    mobile = forms.CharField(max_length=15, required=False, validators=[RegexValidator(r"^[0-9+() -]*$", "Enter a valid phone number.")])
    address = forms.CharField(max_length=200, required=False)

    def clean_email(self):
        email = self.cleaned_data["email"].strip().lower()
        if User.objects.filter(username__iexact=email).exists() or User.objects.filter(email__iexact=email).exists():
            raise forms.ValidationError("An account with this email already exists.")
        return email

    def clean_password(self):
        password = self.cleaned_data["password"]
        validate_password(password)
        return password


class CategoryForm(forms.ModelForm):
    class Meta:
        model = Category
        fields = ["categoryname", "status"]


class PackageTypeForm(forms.ModelForm):
    class Meta:
        model = Packagetype
        fields = ["category", "packagename"]


class PackageForm(forms.ModelForm):
    class Meta:
        model = Package
        fields = ["category", "packagename", "titlename", "packageduration", "price", "description"]
        widgets = {"description": forms.Textarea(attrs={"rows": 4})}

    def clean_price(self):
        from decimal import Decimal, InvalidOperation
        raw = str(self.cleaned_data["price"]).replace(",", "").strip()
        try:
            value = Decimal(raw)
        except InvalidOperation:
            raise forms.ValidationError("Enter a valid amount, for example 1499.00.")
        if not value.is_finite() or value <= 0 or value > Decimal("9999999.99"):
            raise forms.ValidationError("Price must be greater than zero and within the allowed range.")
        rounded = value.quantize(Decimal("0.01"))
        if rounded <= 0:
            raise forms.ValidationError("Price must be at least ₹0.01.")
        return str(rounded)

    def clean(self):
        cleaned = super().clean()
        category = cleaned.get("category")
        package_type = cleaned.get("packagename")
        if category and package_type and package_type.category_id != category.id:
            self.add_error("packagename", "Choose a package type that belongs to the selected category.")
        return cleaned


class TrainerForm(forms.ModelForm):
    class Meta:
        model = Trainer
        fields = ["name", "email", "phone", "specialization", "is_active"]


class BookingForm(forms.ModelForm):
    class Meta:
        model = Booking
        fields = ("bookingnumber", "status")


class AttendanceNoteForm(forms.ModelForm):
    class Meta:
        model = Attendance
        fields = ["notes"]
