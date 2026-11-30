from decimal import Decimal, InvalidOperation
from rest_framework import serializers
from .models import Attendance, Booking, Category, Package, Packagetype, Signup


class CategorySerializer(serializers.ModelSerializer):
    class Meta:
        model = Category
        fields = ["id", "categoryname", "status", "creationdate"]
        read_only_fields = fields


class PackageTypeSerializer(serializers.ModelSerializer):
    class Meta:
        model = Packagetype
        fields = ["id", "category", "packagename", "creationdate"]
        read_only_fields = fields


class PackageSerializer(serializers.ModelSerializer):
    category_name = serializers.CharField(source="category.categoryname", read_only=True, allow_null=True)
    package_type_name = serializers.CharField(source="packagename.packagename", read_only=True, allow_null=True)

    class Meta:
        model = Package
        fields = ["id", "category", "category_name", "packagename", "package_type_name", "titlename", "packageduration", "price", "description", "creationdate"]

    def validate_price(self, value):
        try:
            amount = Decimal(str(value).replace(",", "").strip())
        except (InvalidOperation, TypeError, ValueError):
            raise serializers.ValidationError("Enter a valid numeric price.")
        if not amount.is_finite() or amount <= 0:
            raise serializers.ValidationError("Price must be greater than zero.")
        rounded = amount.quantize(Decimal("0.01"))
        if rounded <= 0:
            raise serializers.ValidationError("Price must be at least 0.01.")
        return str(rounded)

    def validate(self, attrs):
        category = attrs.get("category", getattr(self.instance, "category", None))
        package_type = attrs.get("packagename", getattr(self.instance, "packagename", None))
        if category and package_type and package_type.category_id != category.id:
            raise serializers.ValidationError({"packagename": "Package type must belong to the selected category."})
        return attrs


class BookingSerializer(serializers.ModelSerializer):
    member_name = serializers.CharField(source="register.user.get_full_name", read_only=True, allow_null=True)
    package_title = serializers.CharField(source="package.titlename", read_only=True, allow_null=True)
    status_label = serializers.CharField(source="get_status_display", read_only=True)

    class Meta:
        model = Booking
        fields = ["id", "bookingnumber", "register", "member_name", "package", "package_title", "status", "status_label", "creationdate"]
        read_only_fields = ["bookingnumber", "register", "status", "creationdate"]


class AttendanceSerializer(serializers.ModelSerializer):
    member_name = serializers.CharField(source="member.user.get_full_name", read_only=True)

    class Meta:
        model = Attendance
        fields = ["id", "member", "member_name", "attendance_date", "check_in", "check_out", "notes"]
        read_only_fields = fields
