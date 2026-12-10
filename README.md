# MediCare HMS (Hospital Management System V2)

A hospital management app for three roles (admin, doctor, patient), built on a light stack:

| Layer | Tech |
|---|---|
| Backend API | **Flask 3** + SQLAlchemy 2 + Pydantic (validation) + JWT login |
| Frontend | **Vue 3** (plain JavaScript, Vite) + vue-router |
| Styling | **Bootstrap 5** (SCSS theme) + Bootstrap Icons, light and dark mode |
| Database | **SQLite** (created automatically from the models) |
| Background jobs | **Celery + Redis** (optional: the app also works without Redis) |
| Charts | Chart.js |

No Docker, no React, no Tailwind, no Postgres.

![Landing page](docs/screenshots/landing.png)

## Features

**Patients**: register and log in; search doctors by name, specialization, department or the day they're free; book a morning (08:00–12:00) or evening (16:00–21:00) slot in the next 7 days; reschedule or cancel; pay completed visits with a dummy card/UPI form; see diagnosis, prescription and notes in a timeline; export history as CSV (runs as a background job, with a notification when ready); edit profile.

**Doctors**: dashboard with today's and upcoming visits; record diagnosis, prescription, notes and next visit; cancel a visit; set availability for the next 7 days; see the full history of their assigned patients; view the monthly HTML activity report.

**Admins**: dashboard with stats and charts (appointments per day, by department); add, edit, blacklist or delete doctors and patients; set any doctor's availability; search patients by name, ID or phone and doctors by name or specialization; list and cancel appointments; run the scheduled jobs on demand.

**Background jobs**: daily reminders (email and/or Google Chat webhook) for today's visits; a monthly HTML report emailed to each doctor on the 1st; CSV export of a patient's treatments.

**Also**: caching with expiry (Redis, or in-memory without Redis), responsive layout with a mobile menu, installable as an app (PWA, "add to desktop"), validation in the browser and on the server, dark mode with high-contrast colours.

## Run it locally

You need **Python 3.11+** and **Node.js 20+**.

### 1. Backend (Flask API on port 5000)

```bash
cd backend
python -m venv .venv
# Windows:      .venv\Scripts\activate
# macOS/Linux:  source .venv/bin/activate
pip install -r requirements.txt
python -m scripts.seed_demo     # optional: demo doctors, patients and appointments
python -m app.main              # http://localhost:5000
```

The database is created at `backend/instance/hospital.db` on first run, with the admin account and 5 departments.

### 2. Frontend (Vue on port 5173)

In a second terminal:

```bash
cd frontend
npm install
npm run dev                     # http://localhost:5173
```

Open http://localhost:5173. Vite forwards `/api` calls to Flask.

**One server instead of two:** run `npm run build` once in `frontend`, then just run Flask and open http://localhost:5000. Flask serves the built Vue app too.

### Logins

| Role | Username | Password |
|---|---|---|
| Admin | `admin` | `admin123` |
| Doctor (after seeding) | `dr.aarav`, `dr.priya`, `dr.rohan`, ... | `doctor123` |
| Patient (after seeding) | `rahul`, `kavya`, `arjun`, ... | `patient123` |

### 3. Optional: Redis + Celery (scheduled jobs)

Without Redis, everything still works: the cache is in-memory and the CSV export and "Run" buttons run immediately. To use real background jobs:

1. Start Redis (on Windows use WSL or Memurai; on macOS `brew install redis`; on Linux `sudo apt install redis-server`).
2. Create `backend/.env` from `.env.example` and set `REDIS_URL=redis://localhost:6379/0`.
3. In two more terminals inside `backend` (with the venv active):

```bash
celery -A app.worker worker --loglevel=info      # add --pool=solo on Windows
celery -A app.worker beat --loglevel=info        # daily reminders + monthly reports
```

To see emails locally, run a test SMTP server on port 1025 (for example MailHog or `python -m aiosmtpd -n -l localhost:1025`). For Google Chat reminders, set `GCHAT_WEBHOOK_URL`.

## Tests

```bash
cd backend
pytest -q
```

## Project layout

```
backend/
  app/
    main.py            Flask app factory, error handlers, serves frontend/dist
    web.py             request helpers: db session, auth, role_required, validation
    models.py          SQLAlchemy models (User, DoctorProfile, PatientProfile, Appointment, ...)
    schemas.py         Pydantic input/output schemas
    routes/            auth, common, admin, doctor, patient blueprints
    services/          scheduling rules, jobs (export, reminders, reports), email/GChat
    worker.py          Celery app + beat schedule
    templates/         monthly report HTML
  scripts/seed_demo.py
  tests/
frontend/
  src/
    lib/               api client, store (auth, theme, toasts), formatting
    components/        shared UI (shell, modals, slot picker, charts, ...)
    views/             public, patient, doctor, admin pages
    styles/app.scss    Bootstrap theme + light/dark tokens
```

## Booking rules

- Slots are the next 7 days, two blocks per day: morning 08:00–12:00 and evening 16:00–21:00.
- One patient per block per doctor; a patient can't double-book the same time; past blocks can't be booked.
- Doctors choose which blocks are open. Booked blocks stay open until the visit is completed or cancelled.
- Only booked visits can be completed, cancelled or rescheduled. Payment is available after a completed visit.
- Blacklisted users can't log in, and blacklisted doctors can't be booked.
