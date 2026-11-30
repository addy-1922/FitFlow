# GymFlow — Gym Management System

A Django-based gym operations application upgraded from the original Gym Management System. It supports member accounts, membership plans, booking requests, payment recording, attendance, trainer rosters, and reporting.

## Production deployment on Render

The repository includes a [build script](build.sh) and a [Procfile](Procfile).

On Render, configure:

- **Build Command:** `./build.sh`
- **Start Command:** `gunicorn GymManagementSystem.wsgi:application`
- **Python Version:** `3.12.8` (from `runtime.txt`)

Set these environment variables:

```text
DEBUG=0
SECRET_KEY=<a long random secret>
DATABASE_URL=<the Internal Database URL for your Render PostgreSQL database>
ALLOWED_HOSTS=<your-service>.onrender.com
CSRF_TRUSTED_ORIGINS=https://<your-service>.onrender.com
SECURE_SSL_REDIRECT=1
```

`RENDER_EXTERNAL_HOSTNAME` is provided automatically by Render and does not need to be set manually.

For local setup, copy `.env.example` to `.env` and use SQLite by leaving `DATABASE_URL` unset.
