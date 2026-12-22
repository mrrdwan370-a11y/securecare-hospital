# SecureCare Hospital - Appointment Management System

A complete Django 5 hospital appointment system with three roles, doctor scheduling,
a double-booking-safe booking engine, and a documented security assessment.
University project: Cybersecurity Basics, Option 2 (Secure Web Application).

## Quick start (Windows)

```bat
setup.bat      :: creates the venv, installs requirements, migrates, seeds demo data
run.bat        :: starts the development server
```

Or manually:

```bat
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
copy .env.example .env
python manage.py migrate
python manage.py seed_demo
python manage.py runserver
```

Open http://127.0.0.1:8000

## Demo accounts

| Role | Username | Password |
|------|----------|----------|
| Administrator | admin | Admin@SecureCare2026 |
| Doctor | dr.hassan | Doctor@2026 |
| Patient | omar.patient | Patient@2026 |

Other patients: salma.patient / youssef.patient (Patient@2026).
Other doctors: dr.mona, dr.adel, dr.sara, dr.karim, dr.nour, dr.tarek, dr.hala (Doctor@2026).

## Tests

```bat
python manage.py test
```

58 tests: registration, login, logout, role permissions, doctor and patient
restrictions, administrator permissions, booking, cancellation, schedule validation,
double booking, IDOR, injection-safe queries, CSRF, input validation.

## Project layout

| Path | Contents |
|------|----------|
| `securecare/` | settings, root URLs, WSGI/ASGI |
| `core/` | public home and contact pages, security headers middleware |
| `accounts/` | User model with roles, profiles, registration, login throttling, decorators |
| `hospital/` | specialties, weekly schedules, time off, holidays |
| `appointments/` | Appointment model, booking service layer, patient booking flow |
| `dashboards/` | patient, doctor and administrator dashboards and management screens |
| `auditlog/` | audit log model, helper, blocked-access middleware |
| `securitylab/` | the isolated, deliberately vulnerable SQL injection demo |
| `templates/`, `static/` | Bootstrap 5 / Font Awesome (vendored) and the design system |
| `docs/` | documentation PDF, Arabic study guide, presentation |
| `security_testing/` | the tools used and the real evidence (sqlmap, ZAP, manual tests) |

## Security notes

* The real application is not deliberately vulnerable. The only vulnerable code is
  `securitylab/`, which uses its own fake table, accepts local connections only, and
  is registered in the URL configuration only when `LAB_MODE=True` in `.env`.
* Secrets live in `.env` (never committed). Set a strong `SECRET_KEY` before any deployment.
* `DEBUG=False` plus `ALLOWED_HOSTS` and HTTPS settings for production are already in `settings.py`.
