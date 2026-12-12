<div align="center">

<img src="frontend/icon.svg" alt="MediCare logo" width="64" height="64"/>

# MediCare HMS

**A hospital management system for patients, doctors and admins.**<br/>
Book appointments online, record every visit and manage the hospital from one dashboard.

[![Live demo](https://img.shields.io/badge/Live_demo-medicare--hms-4F46E5?style=flat-square)](https://medicare-hms-5zvd.onrender.com)
[![Python](https://img.shields.io/badge/Python-3.11+-3776AB?style=flat-square&logo=python&logoColor=white)](https://www.python.org)
[![Flask](https://img.shields.io/badge/Flask-3.1-000000?style=flat-square&logo=flask&logoColor=white)](https://flask.palletsprojects.com)
[![Vue](https://img.shields.io/badge/Vue-3.5-42B883?style=flat-square&logo=vuedotjs&logoColor=white)](https://vuejs.org)
[![Bootstrap](https://img.shields.io/badge/Bootstrap-5.3-7952B3?style=flat-square&logo=bootstrap&logoColor=white)](https://getbootstrap.com)

[Live demo](https://medicare-hms-5zvd.onrender.com) · [Features](#features) · [Tech stack](#tech-stack) · [Screenshots](#screenshots) · [Getting started](#getting-started)

</div>

<br/>

<img src="docs/screenshots/landing.png" alt="MediCare landing page" width="100%"/>

## Live demo

**https://medicare-hms-5zvd.onrender.com**

| Role | Username | Password |
|:---|:---|:---|
| Admin | `admin` | `admin123` |
| Doctor | `dr.aarav` | `doctor123` |
| Patient | `rahul` | `patient123` |

The demo runs on a free plan. The first visit after a quiet period can take about a minute, and the demo data resets on each restart.

## Features

**Patients**
- Search doctors by name, specialization, department or free day
- Book, reschedule or cancel a morning (8 AM to 12 PM) or evening (4 PM to 9 PM) slot in the next 7 days
- Pay for completed visits with a demo card or UPI form
- See every diagnosis, prescription and note in a timeline, and export it as CSV

**Doctors**
- See today's and upcoming visits
- Record diagnosis, prescription, notes and the next visit date
- Open or close slots for the next 7 days
- View the full history of their patients and a monthly activity report

**Admins**
- Dashboard with live numbers and charts
- Add, edit, blacklist or remove doctors and patients
- Search across doctors, patients and appointments
- Cancel appointments and run the reminder and report jobs on demand

**Across the app:** light and dark mode, a responsive layout, installable as an app (PWA), and validation in the browser and on the server.

## Tech stack

| Layer | Tech |
|:---|:---|
| Backend | Flask 3, SQLAlchemy 2, Pydantic 2, JWT authentication |
| Frontend | Vue 3 single-file components (`.vue`) and Vue Router 4, loaded from a CDN and compiled in the browser by [vue3-sfc-loader](https://github.com/FranckFreiburger/vue3-sfc-loader). No npm and no build step |
| UI | Bootstrap 5, Bootstrap Icons, Chart.js |
| Database | SQLite |
| Hosting | Render with Gunicorn |

## Screenshots

| Patient dashboard | Booking a slot |
|:---:|:---:|
| <img src="docs/screenshots/patient-dark.png" alt="Patient dashboard" width="100%"/> | <img src="docs/screenshots/booking.png" alt="Booking a slot" width="100%"/> |
| **Admin overview** | **Doctor consultation** |
| <img src="docs/screenshots/admin-dark.png" alt="Admin overview" width="100%"/> | <img src="docs/screenshots/consultation.png" alt="Doctor consultation" width="100%"/> |

## Getting started

Requires Python 3.11 or newer.

```bash
cd backend
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt
python -m scripts.seed_demo      # adds demo doctors, patients and visits
python -m app.main               # http://localhost:5000
```

Flask serves both the API and the frontend, so there is only one server to run. Run the tests with `pytest -q`.

### Scheduled jobs (optional)

Daily visit reminders and monthly doctor reports can run on a schedule with Celery and Redis. Set `REDIS_URL` in `backend/.env`, then start `celery -A app.worker worker` and `celery -A app.worker beat`. Without Redis, admins run these jobs from the dashboard. Emails need SMTP settings (`MAIL_*`) and Google Chat reminders need `GCHAT_WEBHOOK_URL`, as shown in `backend/.env.example`.

## Project structure

```
backend/
  app/        models, API routes, services and the Celery worker
  scripts/    demo data seeder
  tests/      API tests
frontend/
  index.html  loads Vue, Vue Router, Bootstrap, Chart.js and vue3-sfc-loader
  css/        design system for light and dark mode
  src/        main.js, App.vue, router.js, components/, views/, lib/
docs/
  screenshots/
```

<br/>

<div align="center">

Designed & Developed by **Vivek**<br/>
© 2026 All rights reserved.

</div>
