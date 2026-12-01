# GymFlow — Gym Management System

A Django-based gym operations application upgraded from the original Gym Management System. It supports member accounts, membership plans, booking requests, payment recording, attendance, trainer rosters, and reporting.

## 🚀 Live Demo

**Live Application:** https://fitflow-1-9lyk.onrender.com/

**GitHub Repository:** https://github.com/addy-1922/FitFlow


## Production deployment on Render

Configure the Render web service with:

- **Build Command:** `./build.sh` (repairs stale vendor CSS asset paths and strips optional sourcemap references before collecting static files)
- **Start Command:** `gunicorn GymManagementSystem.wsgi:application --bind 0.0.0.0:$PORT`
- **Python version:** pinned to `3.12.8` by the root `.python-version` file

Set these environment variables in Render (use your actual service hostname):

```text
DEBUG=0
SECRET_KEY=<a long random secret>
DATABASE_URL=<the Internal Database URL for your Render PostgreSQL database>
ALLOWED_HOSTS=<your-service>.onrender.com
CSRF_TRUSTED_ORIGINS=https://<your-service>.onrender.com
SECURE_SSL_REDIRECT=1
```

Render also provides `RENDER_EXTERNAL_HOSTNAME`; the Django settings add it automatically to the allowed hosts and trusted HTTPS origins.

For local setup, copy `.env.example` to `.env` and use SQLite by leaving `DATABASE_URL` unset.
