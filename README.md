<!-- MEDICARE HMS README | dark-friendly | mobile-first -->

<div align="center">

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="https://readme-typing-svg.demolab.com?font=Inter&weight=800&size=34&pause=1200&color=2DD4BF&center=true&vCenter=true&width=620&height=70&lines=MediCare+HMS;Book.+Treat.+Track.;One+app+for+the+whole+hospital.">
  <img src="https://readme-typing-svg.demolab.com?font=Inter&weight=800&size=34&pause=1200&color=0F766E&center=true&vCenter=true&width=620&height=70&lines=MediCare+HMS;Book.+Treat.+Track.;One+app+for+the+whole+hospital." alt="MediCare HMS"/>
</picture>

<br/>

<p align="center">
  <b>A hospital management system for admins, doctors and patients</b><br/>
  <i>Book a slot in seconds, record every visit, and keep the whole history in one place</i>
  <br/><b>Flask</b> · <b>Vue 3</b> · <b>Bootstrap 5</b> · <b>SQLite</b>
</p>

<br/>

[![Live](https://img.shields.io/badge/Live-MediCare%20HMS-0F766E?style=for-the-badge&labelColor=1F1D1B)](https://medicare-health-hub.onrender.com)
[![Python](https://img.shields.io/badge/Python-3.11%2B-3776AB?style=for-the-badge&logo=python&logoColor=white)](https://www.python.org)
[![Flask](https://img.shields.io/badge/Flask-3.1-0F766E?style=for-the-badge&logo=flask&logoColor=white&labelColor=1F1D1B)](https://flask.palletsprojects.com)
[![Vue](https://img.shields.io/badge/Vue-3.5%20CDN-42B883?style=for-the-badge&logo=vuedotjs&logoColor=white&labelColor=1F1D1B)](https://vuejs.org)
[![Bootstrap](https://img.shields.io/badge/Bootstrap-5.3-7952B3?style=for-the-badge&logo=bootstrap&logoColor=white&labelColor=1F1D1B)](https://getbootstrap.com)

<br/>

<p>
  <a href="https://medicare-health-hub.onrender.com"><b>Live demo</b></a> &nbsp;•&nbsp;
  <a href="#-features">Features</a> &nbsp;•&nbsp;
  <a href="#-tech-stack">Tech Stack</a> &nbsp;•&nbsp;
  <a href="#-screenshots">Screenshots</a> &nbsp;•&nbsp;
  <a href="#-getting-started">Getting Started</a>
</p>

</div>

---

## <img src="https://api.iconify.design/lucide/heart-pulse.svg?color=%230F766E&width=22&height=22" alt=""/> Overview

**MediCare HMS** brings a hospital's front desk online. Patients find a doctor and book a slot, doctors record each visit, and admins manage people, schedules and reports from one dashboard.

**Live:** https://medicare-health-hub.onrender.com

| Role | Username | Password |
|:---|:---|:---|
| Admin | `admin` | `admin123` |
| Doctor | `dr.aarav` | `doctor123` |
| Patient | `rahul` | `patient123` |

> Hosted on a free plan: the first visit after a quiet spell can take about a minute, and demo data resets on restart.

<div align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="docs/screenshots/landing-dark.png">
    <img src="docs/screenshots/landing.png" alt="MediCare landing page" width="100%"/>
  </picture>
</div>

---

## <img src="https://api.iconify.design/lucide/sparkles.svg?color=%230F766E&width=22&height=22" alt=""/> Features

| Role | Highlights |
|:---|:---|
| **Visitor** | Landing page lists every department and doctor with experience, fee and next free slot, read live from the booking system · *For hospitals* page with a preview of each role |
| **Patient** | Search doctors by name, specialty, department or free day · book, reschedule or cancel a morning or evening slot · pay completed visits (demo card or UPI) · treatment timeline · CSV export |
| **Doctor** | Today's and upcoming visits · record diagnosis, prescription and notes · set availability for the next 7 days · patient history · monthly report with a visit summary and table, in the app's theme |
| **Admin** | Live stats and charts · manage, blacklist or remove doctors and patients · global search · cancel appointments · run the reminder and monthly report jobs on demand |

Also: light mode and a warm dark mode, responsive layout from 375px up, keyboard focus and reduced-motion support, installable as an app (PWA), and validation in the browser and on the server.

---

## <img src="https://api.iconify.design/lucide/layers.svg?color=%230F766E&width=22&height=22" alt=""/> Tech Stack

| Layer | Tech |
|:---|:---|
| Backend | **Flask 3**, SQLAlchemy 2, Pydantic 2, JWT auth |
| Frontend | **Vue 3** single-file components (`.vue`) and **Vue Router 4** from a CDN, compiled in the browser by [vue3-sfc-loader](https://github.com/FranckFreiburger/vue3-sfc-loader). No npm, no build step |
| UI | Bootstrap 5, Bootstrap Icons, Chart.js, Inter and Bricolage Grotesque, with a token-based design system in [`frontend/DESIGN.md`](frontend/DESIGN.md) |
| Database | SQLite |
| Hosting | Render, Gunicorn |

---

## <img src="https://api.iconify.design/lucide/image.svg?color=%230F766E&width=22&height=22" alt=""/> Screenshots

| Patient dashboard | Booking a slot |
|:---:|:---:|
| <img src="docs/screenshots/patient-dark.png" alt="Patient dashboard" width="100%"/> | <img src="docs/screenshots/booking.png" alt="Booking" width="100%"/> |
| **Admin overview** | **Doctor consultation** |
| <img src="docs/screenshots/admin-dark.png" alt="Admin overview" width="100%"/> | <img src="docs/screenshots/consultation.png" alt="Consultation" width="100%"/> |

---

## <img src="https://api.iconify.design/lucide/rocket.svg?color=%230F766E&width=22&height=22" alt=""/> Getting Started

Requires **Python 3.11+**.

```bash
cd backend
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt
python -m scripts.seed_demo      # demo doctors, patients and visits
python -m app.main               # http://localhost:5000
```

Flask serves both the API and the Vue frontend. Run the tests with `pytest -q`.

**Optional, scheduled jobs:** daily reminders and monthly reports can run on a schedule with Celery and Redis. Set `REDIS_URL` in `backend/.env` and start `celery -A app.worker worker` and `celery -A app.worker beat`. Without Redis, admins run these jobs from the dashboard. Email and Google Chat delivery need the `MAIL_*` and `GCHAT_WEBHOOK_URL` settings from `backend/.env.example`.

### Project structure

```
backend/
  app/          Flask app: models, routes, services, optional Celery worker
  scripts/      demo data seeder
  tests/        API tests
frontend/
  index.html    loads Vue, Vue Router, Bootstrap and vue3-sfc-loader from the CDN
  css/          app.css: design tokens and shared classes (light and dark)
  DESIGN.md     colour, type, spacing and motion rules
  src/          main.js, App.vue, router.js, components/*.vue, views/**/*.vue, lib/
```

---

<div align="center">

Designed & Developed by **Vivek**<br/>
© 2026 All rights reserved.

</div>
