"""Background job logic. Called by Celery tasks (app/worker.py) or inline when Redis is not configured."""
import csv
import logging
from datetime import date, datetime, timedelta, timezone
from pathlib import Path

from jinja2 import Environment, FileSystemLoader, select_autoescape
from sqlalchemy import select

from app.core.config import settings
from app.db import SessionLocal
from app.models import BOOKED, Appointment, DoctorProfile, ExportJob, Notification
from app.services.notify import send_email, send_gchat

log = logging.getLogger(__name__)
_jinja = Environment(loader=FileSystemLoader(Path(__file__).resolve().parents[1] / "templates"),
                     autoescape=select_autoescape())


# ---------- CSV export ----------
def build_export(job_id: int) -> None:
    with SessionLocal() as db:
        job = db.get(ExportJob, job_id)
        if not job:
            return
        try:
            rows = db.scalars(
                select(Appointment).where(Appointment.patient_id == job.patient_id)
                .order_by(Appointment.appointment_date.desc())
            ).all()
            patient = rows[0].patient if rows else None
            from app.models import PatientProfile
            patient = patient or db.get(PatientProfile, job.patient_id)
            Path(settings.export_dir).mkdir(parents=True, exist_ok=True)
            name = f"treatments_{job.patient_id}_{datetime.now():%Y%m%d_%H%M%S}.csv"
            with open(Path(settings.export_dir) / name, "w", newline="", encoding="utf-8") as f:
                w = csv.writer(f)
                w.writerow(["user_id", "username", "patient_name", "consulting_doctor", "department",
                            "appointment_date", "slot", "status", "diagnosis", "treatment_prescription",
                            "doctor_notes", "next_visit"])
                for a in rows:
                    t = a.treatment
                    w.writerow([
                        patient.user_id, patient.user.username if patient.user else "", patient.full_name,
                        a.doctor.full_name, a.department.name if a.department else "",
                        a.appointment_date.isoformat(), a.slot or "", a.status,
                        t.diagnosis if t else "", t.prescription if t else "", t.notes if t else "",
                        t.next_visit.isoformat() if t and t.next_visit else "",
                    ])
            job.status, job.file_name = "done", name
            msg = "Your treatment history CSV is ready to download."
        except Exception as e:
            log.exception("Export %s failed", job_id)
            job.status, msg = "failed", f"Your CSV export failed: {e}"
        job.finished_at = datetime.now(timezone.utc)
        if patient and patient.user_id:
            db.add(Notification(user_id=patient.user_id, message=msg, link="/patient/history"))
            if job.status == "done" and patient.email:
                send_email(patient.email, "Your treatment history export is ready",
                           f"Hi {patient.full_name},\n\n{msg} Log in to MediCare HMS to download it.")
        db.commit()


def enqueue_export(job_id: int) -> None:
    if settings.redis_url:
        try:
            from app.worker import export_csv_task

            export_csv_task.delay(job_id)
            return
        except Exception as e:  # broker down: do it now rather than lose the job
            log.warning("Celery unavailable (%s), running export inline", e)
    build_export(job_id)


# ---------- daily reminders ----------
def send_daily_reminders(for_date: date | None = None) -> int:
    from app.services.scheduling import today
    for_date = for_date or today()
    sent = 0
    with SessionLocal() as db:
        apts = db.scalars(select(Appointment).where(Appointment.appointment_date == for_date,
                                                    Appointment.status == BOOKED)).all()
        for a in apts:
            p = a.patient
            when = f"{a.appointment_time.strftime('%I:%M %p')} ({(a.slot or '').title()} block)"
            text = (f"Hi {p.full_name}, this is a reminder of your visit today at {when} "
                    f"with Dr. {a.doctor.full_name} ({a.doctor.specialization}). Please arrive 10 minutes early.")
            ok = send_email(p.email, "Reminder: your hospital visit today", text) if p.email else False
            ok = send_gchat(text) or ok
            if p.user_id:
                db.add(Notification(user_id=p.user_id, message=f"Reminder: visit today at {when} with Dr. {a.doctor.full_name}",
                                    link="/patient"))
            sent += 1 if ok else 0
        db.commit()
    log.info("Daily reminders: %s appointments, %s delivered", len(apts), sent)
    return len(apts)


# ---------- monthly doctor report ----------
def previous_month(ref: date | None = None) -> tuple[date, date]:
    from app.services.scheduling import today
    ref = ref or today()
    last = ref.replace(day=1) - timedelta(days=1)
    return last.replace(day=1), last


def monthly_report_data(db, doctor: DoctorProfile, start: date, end: date) -> dict:
    """Numbers and rows for one doctor's month, shared by the email and the in-app report."""
    apts = db.scalars(
        select(Appointment).where(Appointment.doctor_id == doctor.id, Appointment.appointment_date >= start,
                                  Appointment.appointment_date <= end)
        .order_by(Appointment.appointment_date, Appointment.appointment_time)
    ).all()
    by_status = {s: sum(1 for a in apts if a.status == s) for s in ("completed", "cancelled", "booked")}
    summary = [("Appointments", len(apts)), ("Completed", by_status["completed"]),
               ("Cancelled", by_status["cancelled"]),
               ("Patients", len({a.patient_id for a in apts}))]
    return {"doctor": doctor, "appointments": apts, "summary": summary, "month_label": start.strftime("%B %Y")}


def render_monthly_report(db, doctor: DoctorProfile, start: date, end: date) -> str:
    return _jinja.get_template("monthly_report.html").render(**monthly_report_data(db, doctor, start, end))


def send_monthly_reports(ref: date | None = None) -> int:
    start, end = previous_month(ref)
    count = 0
    with SessionLocal() as db:
        for d in db.scalars(select(DoctorProfile).where(DoctorProfile.is_blacklisted.is_(False))):
            html = render_monthly_report(db, d, start, end)
            email = d.user.email if d.user else None
            if email:
                send_email(email, f"Your activity report for {start:%B %Y}",
                           f"Your monthly activity report for {start:%B %Y} is attached as HTML.", html)
            if d.user_id:
                db.add(Notification(user_id=d.user_id, message=f"Your {start:%B %Y} activity report is ready.",
                                    link="/doctor/report"))
            count += 1
        db.commit()
    return count
