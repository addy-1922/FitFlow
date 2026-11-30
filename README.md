# GymFlow — Gym Management System

A Django-based gym operations application upgraded from the original Gym Management System. It supports member accounts, membership plans, booking requests, payment recording, attendance, trainer records, operational reports, and a REST API.

## Highlights

- Separate member and staff/admin sign-in flows.
- Role-based protection for administrative pages and operations.
- Member registration, profile updates, and password changes with password validation.
- Membership category, type, and plan management with positive-price validation.
- Booking requests with duplicate-pending-booking protection.
- Booking ownership checks so members can only view their own booking details.
- Manual payment ledger with decimal validation, automatic partial/full status, and overpayment protection.
- Daily member check-in/check-out with one attendance record per member per local date.
- Trainer directory with active/inactive status.
- Admin dashboard with KPIs, recent bookings, a six-month recorded-revenue trend, and booking-status chart.
- Booking and member registration date-range reports.
- REST API for categories, packages, bookings, and admin-only attendance records.
- Environment-based secrets, PostgreSQL support, WhiteNoise static serving, and Gunicorn deployment configuration.

## Technology

- Python 3.12
- Django 5.2
- Django REST Framework
- SQLite for local development; PostgreSQL through `DATABASE_URL` in production
- Bootstrap-based existing frontend + Chart.js dashboard charts
- WhiteNoise and Gunicorn for production deployment

## Run locally (Windows)

The ZIP intentionally does not contain a pre-built SQLite database. The database tables are created by Django migrations. **Run the setup script before opening the site**; this prevents errors such as `no such table: gym_package`.

1. Install Python 3.12 or newer and enable **Add Python to PATH** during installation.
2. Extract the complete ZIP folder.
3. Double-click `setup_windows.bat`. It creates a virtual environment, installs the requirements, and runs `python manage.py migrate` to create all database tables.
4. In the project folder, open Command Prompt and run ` .venv\Scripts\activate `, then `python manage.py createsuperuser` to create the staff/admin account.
5. Double-click `run_windows.bat` whenever you want to start the project. It checks/applies migrations and runs Django's system check before starting the server.

Open `http://127.0.0.1:8000/` for the public gym site or `http://127.0.0.1:8000/admin-login/` for the staff login page.

### Manual setup (Windows, macOS, or Linux)

```bash
python -m venv .venv
# Windows PowerShell: .venv\Scripts\Activate.ps1
# macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
python manage.py migrate --noinput
python manage.py check
python manage.py createsuperuser
python manage.py runserver
```

If the project reports a missing database table, stop the server and run `python manage.py migrate` from the folder containing `manage.py`. Do not delete `db.sqlite3` or run `flush` as a workaround; migrations create missing tables without wiping existing records.

Open `http://127.0.0.1:8000/` for the public gym site or `http://127.0.0.1:8000/admin-login/` for the staff login page.

The original SQLite database is intentionally not included. Create fresh local data after running migrations. Use the Django admin at `/django-admin/` for initial data management if desired.

## Main routes

| Route | Purpose | Access |
|---|---|---|
| `/` | Public site and membership plans | Public |
| `/registration/` | Member registration | Public |
| `/user_login/` | Member sign-in | Public |
| `/admin-login/` | Staff sign-in | Public |
| `/admin_home/` | Operations dashboard | Staff |
| `/managePackage/` | Membership plan management | Staff |
| `/new_booking/` | Booking queue | Staff |
| `/trainers/` | Trainer directory | Staff |
| `/attendance/` | Daily attendance report | Staff |
| `/booking_history/` | Member's own bookings and attendance actions | Member |

## REST API

The API is mounted at `/api/` and uses Django REST Framework session/basic authentication.

| Endpoint | Methods | Access |
|---|---|---|
| `/api/categories/` | GET | Public |
| `/api/packages/` | GET; staff can also POST/PUT/PATCH/DELETE | Public read, staff write |
| `/api/bookings/` | GET, POST | Authenticated; member results are scoped to their own account |
| `/api/attendance/` | GET | Staff only |

Browsable API login/logout is available at `/api-auth/`.

## Production environment variables

Set these on Render/Railway/your server (do not commit real secrets):

```text
DEBUG=0
SECRET_KEY=<long-random-secret>
ALLOWED_HOSTS=<your-hostname>
CSRF_TRUSTED_ORIGINS=https://<your-hostname>
DATABASE_URL=postgresql://<user>:<password>@<host>:5432/<database>
SECURE_SSL_REDIRECT=1
```

A `Procfile` is included for Gunicorn. On Render, use the build command:

```bash
pip install -r requirements.txt && python manage.py collectstatic --noinput && python manage.py migrate
```

Start command:

```bash
gunicorn GymManagementSystem.wsgi:application
```

## Tests

```bash
python manage.py test gym
```

The included tests cover staff-only access, booking ownership, POST-only booking creation, payment calculations, attendance idempotency, and API visibility/scoping.

## Important scope notes

- Payments are recorded manually by staff. No payment gateway (Razorpay/Stripe) is connected and the app must not be presented as processing real online payments.
- Revenue charts reflect payment-history entries, not bank-settled transactions.
- Attendance currently allows one check-in and one check-out per member per local date.
- Membership validity/automatic expiry reminders, trainer-to-member scheduling, email/SMS notifications, and background jobs are not included yet.
- Review production security settings, create a dedicated database, configure backups, and run the full test suite before handling real member data.
