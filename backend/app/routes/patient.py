import secrets
from pathlib import Path

from flask import Blueprint, send_file
from sqlalchemy import or_, select

from app.core import cache
from app.core.config import settings
from app.models import BOOKED, CANCELLED, COMPLETED, Appointment, DoctorProfile, ExportJob, Payment
from app.schemas import (AppointmentOut, BookIn, ExportJobOut, PatientOut, PatientUpdate, PaymentIn,
                         RescheduleIn)
from app.services import scheduling
from app.services.jobs import enqueue_export
from app.web import ApiError, db, get_or_404, my_patient, out, parse, role_required

bp = Blueprint("patient", __name__, url_prefix="/api/patient")


@bp.before_request
@role_required("patient")
def _only_patient():
    """Every route in this blueprint requires the patient role."""


def _own(appointment_id) -> Appointment:
    apt = get_or_404(Appointment, appointment_id, "Appointment not found.")
    if apt.patient_id != my_patient().id:
        raise ApiError("You do not have permission to access this appointment.", 403)
    return apt


@bp.get("/dashboard")
def dashboard():
    s, p, t = db(), my_patient(), scheduling.today()
    upcoming = s.scalars(select(Appointment).where(Appointment.patient_id == p.id, Appointment.appointment_date >= t,
                                                   Appointment.status == BOOKED)
                         .order_by(Appointment.appointment_date, Appointment.appointment_time)).all()
    past = s.scalars(select(Appointment).where(Appointment.patient_id == p.id,
                                               or_(Appointment.appointment_date < t,
                                                   Appointment.status.in_([COMPLETED, CANCELLED])))
                     .order_by(Appointment.appointment_date.desc(), Appointment.appointment_time.desc()).limit(10)).all()
    return out({"patient": PatientOut.of(p), "upcoming": [AppointmentOut.of(a) for a in upcoming],
                "past": [AppointmentOut.of(a) for a in past]})


@bp.post("/appointments")
def book():
    body = parse(BookIn)
    doctor = get_or_404(DoctorProfile, body.doctor_id, "Doctor not found.")
    try:
        apt = scheduling.book(db(), doctor, my_patient(), body.date, body.slot, body.reason)
    except scheduling.BookingError as e:
        raise ApiError(str(e))
    cache.invalidate("admin:stats")
    return out(AppointmentOut.of(apt), 201)


@bp.post("/appointments/<int:appointment_id>/reschedule")
def reschedule(appointment_id):
    apt, body = _own(appointment_id), parse(RescheduleIn)
    try:
        scheduling.reschedule(db(), apt, body.date, body.slot)
    except scheduling.BookingError as e:
        raise ApiError(str(e))
    return out(AppointmentOut.of(apt))


@bp.post("/appointments/<int:appointment_id>/cancel")
def cancel(appointment_id):
    apt = _own(appointment_id)
    if apt.status != BOOKED:
        raise ApiError("Only booked appointments can be cancelled.")
    apt.status = CANCELLED
    db().commit()
    cache.invalidate("admin:stats")
    return out(AppointmentOut.of(apt))


@bp.get("/history")
def history():
    rows = db().scalars(select(Appointment).where(Appointment.patient_id == my_patient().id)
                        .order_by(Appointment.appointment_date.desc(), Appointment.appointment_time.desc())).all()
    return out([AppointmentOut.of(a) for a in rows])


@bp.get("/profile")
def profile():
    return out(PatientOut.of(my_patient()))


@bp.put("/profile")
def update_profile():
    p, body = my_patient(), parse(PatientUpdate)
    for k, v in body.model_dump().items():
        setattr(p, k, v)
    db().commit()
    return out(PatientOut.of(p))


# ---------- dummy payment ----------
@bp.post("/appointments/<int:appointment_id>/pay")
def pay(appointment_id):
    """Dummy payment portal: validates the form and records a fake receipt. No card data is stored."""
    s, apt, body = db(), _own(appointment_id), parse(PaymentIn)
    if apt.status != COMPLETED:
        raise ApiError("Payment is only available after a completed visit.")
    if apt.payment:
        raise ApiError("This visit has already been paid.")
    s.add(Payment(appointment_id=apt.id, amount=apt.doctor.consultation_fee, method=body.method,
                  reference="PAY-" + secrets.token_hex(4).upper()))
    s.commit()
    s.refresh(apt)
    return out(AppointmentOut.of(apt))


# ---------- CSV export (async job) ----------
@bp.post("/exports")
def start_export():
    s = db()
    job = ExportJob(patient_id=my_patient().id)
    s.add(job)
    s.commit()
    enqueue_export(job.id)
    s.refresh(job)
    return out(ExportJobOut.model_validate(job, from_attributes=True), 202)


@bp.get("/exports")
def list_exports():
    rows = db().scalars(select(ExportJob).where(ExportJob.patient_id == my_patient().id)
                        .order_by(ExportJob.created_at.desc()).limit(10)).all()
    return out([ExportJobOut.model_validate(j, from_attributes=True) for j in rows])


@bp.get("/exports/<int:job_id>/download")
def download_export(job_id):
    job = get_or_404(ExportJob, job_id, "Export not found.")
    if job.patient_id != my_patient().id:
        raise ApiError("You do not have permission to access this export.", 403)
    if job.status != "done" or not job.file_name:
        raise ApiError("This export is not ready yet.")
    path = Path(settings.export_dir) / job.file_name
    if not path.exists():
        raise ApiError("Export file not found.", 404)
    return send_file(path, mimetype="text/csv", as_attachment=True, download_name=job.file_name)
