<!-- MEDICARE HMS README | dark-friendly | mobile-first -->

<div align="center">

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="https://readme-typing-svg.demolab.com?font=Inter&weight=800&size=34&pause=1200&color=A5B4FC&center=true&vCenter=true&width=620&height=70&lines=MediCare+HMS;Book.+Treat.+Track.;One+app+for+the+whole+hospital.">
  <img src="https://readme-typing-svg.demolab.com?font=Inter&weight=800&size=34&pause=1200&color=4F46E5&center=true&vCenter=true&width=620&height=70&lines=MediCare+HMS;Book.+Treat.+Track.;One+app+for+the+whole+hospital." alt="MediCare HMS"/>
</picture>

<br/>

<p align="center">
  <b>A hospital management system for admins, doctors and patients</b><br/>
  <i>Book a slot in seconds, record every visit, and keep the whole history in one place</i>
  <br/><b>Flask</b> · <b>Vue 3</b> · <b>Bootstrap 5</b> · <b>SQLite</b> · <b>Celery</b>
</p>

<br/>

[![Live](https://img.shields.io/badge/Live-MediCare%20HMS-818CF8?style=for-the-badge&labelColor=1F1D1B)](https://medicare-hms-5zvd.onrender.com)
[![Python](https://img.shields.io/badge/Python-3.11%2B-3776AB?style=for-the-badge&logo=python&logoColor=white)](https://www.python.org)
[![Flask](https://img.shields.io/badge/Flask-3.1-4F46E5?style=for-the-badge&logo=flask&logoColor=white&labelColor=1F1D1B)](https://flask.palletsprojects.com)
[![Vue](https://img.shields.io/badge/Vue-3.5%20CDN-42B883?style=for-the-badge&logo=vuedotjs&logoColor=white&labelColor=1F1D1B)](https://vuejs.org)
[![Bootstrap](https://img.shields.io/badge/Bootstrap-5.3-7952B3?style=for-the-badge&logo=bootstrap&logoColor=white&labelColor=1F1D1B)](https://getbootstrap.com)
[![Render](https://img.shields.io/badge/Hosting-Render-46E3B7?style=for-the-badge&logo=render&logoColor=white&labelColor=1F1D1B)](https://render.com)

<br/>

<p>
  <a href="#-overview">Overview</a> &nbsp;•&nbsp;
  <a href="#-key-features">Features</a> &nbsp;•&nbsp;
  <a href="#-tech-stack">Stack</a> &nbsp;•&nbsp;
  <a href="#-screenshots">Screenshots</a> &nbsp;•&nbsp;
  <a href="#-project-structure">Structure</a> &nbsp;•&nbsp;
  <a href="#-getting-started">Get Started</a> &nbsp;•&nbsp;
  <a href="#-deploy-on-render">Deploy</a> &nbsp;•&nbsp;
  <a href="#-known-limits">Limits</a>
</p>

</div>

---

## <img src="https://api.iconify.design/lucide/heart-pulse.svg?color=%234F46E5&width=22&height=22" alt=""/> Overview

> **MediCare HMS** replaces the phone calls and paper registers of a hospital front desk. Patients find a doctor and book a morning or evening slot, doctors record the diagnosis and prescription after each visit, and admins manage people, schedules and reports from one dashboard.

**Live:** https://medicare-hms-5zvd.onrender.com (free hosting, the first visit after idle can take about a minute to wake up)

| The problem | What MediCare does |
|:---|:---|
| Booking means calling the front desk | Patients pick an open slot in the next 7 days, online |
| Double bookings and clashes | One patient per slot per doctor, enforced on the server |
| Visit notes get lost on paper | Diagnosis, prescription and notes saved to a timeline |
| Admins have no overview | Live stats, charts, search and one-click jobs |

<div align="center">
  <img src="docs/screenshots/landing.png" alt="MediCare landing page" width="100%"/>
</div>

---

## <img src="https://api.iconify.design/lucide/sparkles.svg?color=%234F46E5&width=22&height=22" alt=""/> Key Features

| Role | What they get |
|:---|:---|
| **Patients** | Register and log in, search doctors by name, specialization, department or free day, book, reschedule or cancel a slot, pay completed visits with a demo card or UPI form, see a treatment timeline, export history as CSV, edit profile |
| **Doctors** | Today's and upcoming visits, record diagnosis, prescription, notes and next visit, set availability for the next 7 days, full history of assigned patients, monthly HTML activity report |
| **Admins** | Dashboard with stats and charts, add, edit, blacklist or delete doctors and patients, set any doctor's availability, global search, list and cancel appointments, run scheduled jobs on demand |

### Background jobs

| Job | When | What it does |
|:---|:---|:---|
| Daily reminders | Every morning | Email and Google Chat reminder for today's visits |
| Monthly report | 1st of the month | HTML activity report emailed to each doctor |
| CSV export | On request | Patient's treatment history as a CSV, with a notification when ready |

### Also included

- SaaS-style interface with **light and dark mode**, an indigo and violet palette, smooth page transitions, scroll animations and counting stats
- Responsive layout with a mobile menu
- Installable as an app (PWA)
- Validation in the browser and on the server
- Caching with expiry (Redis, or in memory without it)

---

## <img src="https://api.iconify.design/lucide/layers.svg?color=%234F46E5&width=22&height=22" alt=""/> Tech Stack

| Layer | Tech |
|:---|:---|
| Backend API | **Flask 3**, SQLAlchemy 2, Pydantic 2, JWT login |
| Frontend | **Vue 3** single-file components (`.vue`) and **Vue Router 4**, all loaded from a CDN. The `.vue` files are compiled in the browser by [vue3-sfc-loader](https://github.com/FranckFreiburger/vue3-sfc-loader), so there is no npm and no build step |
| Styling | **Bootstrap 5** and Bootstrap Icons with a custom light and dark theme |
| Database | **SQLite**, created automatically from the models |
| Jobs | **Celery and Redis** (optional, jobs run inline without Redis) |
| Charts | Chart.js |
| Hosting | Render (Gunicorn web service) |

The only thing you install is Python. Flask serves both the API and the frontend, so there is one server to run.

---

## <img src="https://api.iconify.design/lucide/image.svg?color=%234F46E5&width=22&height=22" alt=""/> Screenshots

| Patient dashboard (dark) | Booking a slot |
|:---:|:---:|
| <img src="docs/screenshots/patient-dark.png" alt="Patient dashboard" width="100%"/> | <img src="docs/screenshots/booking.png" alt="Booking" width="100%"/> |
| **Admin dashboard (dark)** | **Doctor consultation** |
| <img src="docs/screenshots/admin-dark.png" alt="Admin dashboard" width="100%"/> | <img src="docs/screenshots/consultation.png" alt="Consultation" width="100%"/> |

<div align="center">
  <img src="docs/screenshots/mobile-booking.png" alt="Mobile booking" width="260"/>
</div>

---

## <img src="https://api.iconify.design/lucide/folder-tree.svg?color=%234F46E5&width=22&height=22" alt=""/> Project Structure

```
Hospital-Management/
├── backend/
│   ├── app/
│   │   ├── main.py           Flask app factory, error handlers, serves the frontend
│   │   ├── web.py            DB session, auth, role checks, validation helpers
│   │   ├── models.py         User, DoctorProfile, PatientProfile, Appointment, ...
│   │   ├── schemas.py        Pydantic input and output schemas
│   │   ├── routes/           auth, common, admin, doctor, patient blueprints
│   │   ├── services/         booking rules, jobs, email and Google Chat
│   │   ├── worker.py         Celery app and beat schedule
│   │   └── templates/        monthly report HTML
│   ├── scripts/seed_demo.py  demo doctors, patients and visits
│   ├── tests/                API tests (pytest)
│   └── requirements.txt
├── frontend/
│   ├── index.html            loads Vue, Vue Router, Bootstrap, Chart.js and vue3-sfc-loader from the CDN
│   ├── css/app.css           design system, light and dark theme, animations
│   ├── src/
│   │   ├── main.js           creates the Vue app and the v-reveal directive
│   │   ├── App.vue           root component
│   │   ├── router.js         pages and role-based route guard
│   │   ├── lib/              API client, store, formatting helpers
│   │   ├── components/       AppShell.vue, AppModal.vue, SlotPicker.vue, BarChart.vue, ...
│   │   └── views/            public, patient, doctor and admin pages (.vue)
│   └── sw.js, manifest.webmanifest, icon.svg   installable app
├── docs/screenshots/
└── render.yaml               Render Blueprint (one web service)
```

---

## <img src="https://api.iconify.design/lucide/rocket.svg?color=%234F46E5&width=22&height=22" alt=""/> Getting Started

You need **Python 3.11+** and an internet connection (the browser loads Vue and Bootstrap from a CDN).

```bash
cd backend
python -m venv .venv
# Windows:      .venv\Scripts\activate
# macOS/Linux:  source .venv/bin/activate
pip install -r requirements.txt
python -m scripts.seed_demo     # optional: demo doctors, patients and visits
python -m app.main              # http://localhost:5000
pytest -q                       # API tests
```

The database is created at `backend/instance/hospital.db` on first run, with the admin account and 5 departments.

### Demo logins

| Role | Username | Password |
|:---|:---|:---|
| Admin | `admin` | `admin123` |
| Doctor | `dr.aarav`, `dr.priya`, `dr.rohan`, ... | `doctor123` |
| Patient | `rahul`, `kavya`, `arjun`, ... | `patient123` |

### Optional: Redis and Celery

Without Redis everything still works: the cache is in memory and the CSV export and "Run" buttons run immediately. For real background jobs:

1. Start Redis (WSL or Memurai on Windows, `brew install redis` on macOS, `sudo apt install redis-server` on Linux).
2. Create `backend/.env` and set `REDIS_URL=redis://localhost:6379/0`.
3. In two more terminals inside `backend`:

```bash
celery -A app.worker worker --loglevel=info      # add --pool=solo on Windows
celery -A app.worker beat --loglevel=info        # daily reminders and monthly reports
```

For local emails run a test SMTP server on port 1025 (MailHog, or `python -m aiosmtpd -n -l localhost:1025`). For Google Chat reminders set `GCHAT_WEBHOOK_URL`.

---

## <img src="https://api.iconify.design/lucide/cloud-upload.svg?color=%234F46E5&width=22&height=22" alt=""/> Deploy on Render

The repo includes a `render.yaml` Blueprint, so deploying takes a few clicks:

1. In Render, choose **New > Blueprint** and pick this repository.
2. Render reads `render.yaml`: a free Python web service in Singapore, built from `backend/`, with a generated `SECRET_KEY`.
3. Click **Apply**. The start command creates the database with demo data, then runs Gunicorn.

---

## <img src="https://api.iconify.design/lucide/calendar-check.svg?color=%234F46E5&width=22&height=22" alt=""/> Booking Rules

- Slots cover the next 7 days, two blocks per day: morning 08:00 to 12:00 and evening 16:00 to 21:00.
- One patient per block per doctor, a patient can't double-book the same time, and past blocks can't be booked.
- Doctors choose which blocks are open. Booked blocks stay taken until the visit is completed or cancelled.
- Only booked visits can be completed, cancelled or rescheduled. Payment opens after a completed visit.
- Blacklisted users can't log in, and blacklisted doctors can't be booked.

---

## <img src="https://api.iconify.design/lucide/shield-check.svg?color=%234F46E5&width=22&height=22" alt=""/> Known Limits

- **Free hosting sleeps.** The Render free plan sleeps after 15 minutes idle, so the first visit after that can take about a minute to wake up.
- **Live demo data resets.** The free plan has no persistent disk, so the SQLite database is rebuilt with demo data on each restart or deploy.
- **No queued jobs in the demo.** The live demo runs without Redis, so exports and job buttons run inline. Scheduled reminders and monthly reports need the Celery setup above.
- **No real email in the demo.** Emails need an SMTP server set through the `MAIL_*` variables.
- **Payments are a demo.** The card and UPI form records a payment but charges nothing.

---

<div align="center">

Designed & Developed by **Vivek**<br/>
© 2026 All rights reserved.<br/>
<a href="https://medicare-hms-5zvd.onrender.com">Live demo</a>

</div>
