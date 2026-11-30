import django.utils.timezone
from django.db import migrations, models
import django.db.models.deletion


class Migration(migrations.Migration):
    dependencies = [("gym", "0003_auto_20230518_1831")]

    operations = [
        migrations.CreateModel(
            name="Trainer",
            fields=[
                ("id", models.AutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("name", models.CharField(max_length=120)),
                ("email", models.EmailField(blank=True, max_length=254)),
                ("phone", models.CharField(blank=True, max_length=15)),
                ("specialization", models.CharField(blank=True, max_length=120)),
                ("is_active", models.BooleanField(default=True)),
                ("joined_on", models.DateField(default=django.utils.timezone.localdate)),
            ],
            options={"ordering": ["name"]},
        ),
        migrations.CreateModel(
            name="Attendance",
            fields=[
                ("id", models.AutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("attendance_date", models.DateField(default=django.utils.timezone.localdate)),
                ("check_in", models.DateTimeField(default=django.utils.timezone.now)),
                ("check_out", models.DateTimeField(blank=True, null=True)),
                ("notes", models.CharField(blank=True, max_length=250)),
                ("member", models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name="attendance_records", to="gym.signup")),
            ],
            options={"ordering": ["-attendance_date", "-check_in"]},
        ),
        migrations.AddConstraint(
            model_name="attendance",
            constraint=models.UniqueConstraint(fields=("member", "attendance_date"), name="one_attendance_per_member_per_day"),
        ),
    ]
