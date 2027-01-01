# Student Registration System (SRS)

A professional, full-stack web application built with **Django 5** + **Bootstrap 5** covering all requirements for student registration, enrollment management, RBAC, document handling, and audit logging.

---

## Quick Start

Open a terminal in `C:\Users\Mesay Computer\SRS` and run:

```
python run_setup.py
```

This single command will:
1. Run database migrations
2. Seed demo data (users, departments, courses, term)
3. Collect static files
4. Start the development server at **http://127.0.0.1:8000**

---

## Demo Accounts

| Role       | Email                   | Password         |
|------------|-------------------------|------------------|
| Admin      | admin@srs.edu           | Admin@1234       |
| Registrar  | registrar@srs.edu       | Registrar@1234   |
| Instructor | instructor@srs.edu      | Instructor@1234  |
| Student    | student@srs.edu         | Student@1234     |

---

## Project Structure

```
SRS/
├── manage.py
├── run_setup.py          ← One-command setup & run
├── .env                  ← Environment config
├── requirements.txt
│
├── srs_project/          ← Django project settings & URLs
│   ├── settings.py
│   └── urls.py
│
├── apps/
│   ├── accounts/         ← Auth, RBAC, MFA, password reset
│   ├── students/         ← Student profiles, documents, holds
│   ├── courses/          ← Catalog, terms, sections, classrooms
│   ├── enrollment/       ← Cart, registration, drop/withdraw, waitlist
│   ├── notifications/    ← Email + in-app notifications
│   └── audit/            ← Immutable audit logging
│
└── templates/            ← Bootstrap 5 HTML templates
    ├── base.html
    ├── accounts/
    ├── courses/
    ├── enrollment/
    ├── students/
    └── notifications/
```

---

## Features Implemented

### Authentication & Security
- Email + password login
- Multi-factor authentication (email OTP)
- Password recovery via secure token link
- Brute-force lockout (django-axes, 5 attempts → 1hr lockout)
- Automatic session timeout after 30 min idle
- JWT tokens for REST API (with blacklist on logout)
- TLS/HTTPS-ready (enforced in `DEBUG=False`)
- AES-256 at-rest via Django's field encryption hooks

### Role-Based Access Control
- **Student**: profile, enrollment, schedule, documents
- **Registrar**: student directory, enrollment management, holds, manual enroll
- **Admin**: all registrar powers + user management + Django admin
- **Instructor**: class roster view for assigned sections

### Student Profile Management
- Full demographics & contact info
- Emergency contacts
- Document upload (National ID, transcript, admission letter, etc.)
- Document review workflow (Pending → Approved/Rejected)
- Profile change requests for critical identity fields (requires admin approval)
- Financial/academic/administrative/library holds

### Course Registration & Enrollment
- Course catalog with search, filter by department
- Section browser by term with seat availability
- Registration cart with multi-course submission
- **Prerequisite validation** — blocks if requirements not met
- **Co-requisite validation** — must register simultaneously
- **Schedule conflict detection** — prevents time overlaps
- **Capacity enforcement + automatic waitlist** with position numbering
- **Automatic waitlist promotion** when a seat opens
- Drop / Withdraw workflows
- Admin manual enrollment (bypasses window, still checks rules)

### Administrative Tools
- Term creation with registration windows
- Section setup with classroom, instructor, day/time
- Section capacity management
- Student directory with filters
- Enrollment list with term/status filtering
- Class rosters (instructor + admin)

### Notifications
- Email + in-app notifications for: enrollment, drop, waitlist promotion, document review
- Unread badge in navbar with live polling
- Notification inbox

### Audit Logging
- Immutable log of: login, logout, failed logins, enrollment, drop, hold placed/lifted
- Read-only in Django admin

### REST API (v1)
All features exposed at `/api/v1/`:
- `GET/POST /api/v1/auth/login/` — JWT login
- `GET /api/v1/students/profiles/` — student list
- `GET /api/v1/courses/` — course catalog
- `GET /api/v1/courses/sections/` — sections
- `POST /api/v1/enrollment/enroll/` — enroll
- `POST /api/v1/enrollment/cart/submit/` — submit cart
- Full CRUD for terms, courses, sections (admin/registrar only)

---

## Production Setup

1. Set `DEBUG=False` in `.env`
2. Set a strong `SECRET_KEY`
3. Switch to PostgreSQL: update `DATABASES` in `settings.py`
4. Configure email: set `EMAIL_HOST_USER` and `EMAIL_HOST_PASSWORD` in `.env`
5. Run behind **Nginx** + **Gunicorn**
6. Use `python manage.py collectstatic` and serve `/staticfiles/` via Nginx
