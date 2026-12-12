from datetime import timedelta

from flask import Blueprint, request
from sqlalchemy import String, cast, delete, func, or_, select

from app.core import cache
from app.core.config import settings
from app.core.security import hash_password
from app.models import (BOOKED, CANCELLED, COMPLETED, Appointment, Department, DoctorProfile, ExportJob,
                        PatientProfile, User)
from app.schemas import (AppointmentOut, AvailabilityIn, AvailabilityOut, BlacklistIn, DoctorCreate, DoctorOut,
                         DoctorUpdate, PatientOut, PatientUpdate, StatsOut)
from app.services import jobs
from app.services.scheduling import doctor_week_state, set_doctor_week, today
from app.web import ApiError, db, get_or_404, out, parse, role_required

bp = Blueprint("admin", __name__, url_prefix="/api/admin")


@bp.before_request
@role_required("admin")
def _only_admin():
    """Every route in this blueprint requires the admin role."""


def _invalidate():
    cache.invalidate("departments", "admin:stats")


# ---------- dashboard ----------
def _stats() -> dict:
    s, t = db(), today()
    count = lambda *w: s.scalar(select(func.count(Appointment.id)).where(*w)) or 0  # noqa: E731
    by_dep = s.execute(
        select(func.coalesce(Department.name, "Unassigned"), func.count(Appointment.id))
        .select_from(Appointment).outerjoin(Department, Appointment.department_id == Department.id)
        .group_by(Department.name)
    ).all()
    start = t - timedelta(days=13)
    rows = dict(s.execute(
        select(Appointment.appointment_date, func.count(Appointment.id))
        .where(Appointment.appointment_date >= start, Appointment.appointment_date <= t + timedelta(days=6))
        .group_by(Appointment.appointment_date)
    ).all())
    return StatsOut(
        doctor_count=s.scalar(select(func.count(DoctorProfile.id))) or 0,
        patient_count=s.scalar(select(func.count(PatientProfile.id))) or 0,
        appointment_count=count(),
        upcoming_count=count(Appointment.status == BOOKED, Appointment.appointment_date >= t),
        completed_count=count(Appointment.status == COMPLETED),
        cancelled_count=count(Appointment.status == CANCELLED),
        by_department=[{"department": n, "count": c} for n, c in by_dep],
        by_day=[{"date": (start + timedelta(days=i)).isoformat(), "count": rows.get(start + timedelta(days=i), 0)}
                for i in range(20)],
    ).model_dump(mode="json")


@bp.get("/stats")
def stats():
    return out(cache.cached("admin:stats", _stats, ttl=60))


# ---------- doctors ----------
def _doctors(q: str):
    query = select(DoctorProfile).order_by(DoctorProfile.full_name)
    if q.strip():
        like = f"%{q.strip().lower()}%"
        query = query.where(or_(func.lower(DoctorProfile.full_name).like(like),
                                func.lower(DoctorProfile.specialization).like(like)))
    return [DoctorOut.of(d) for d in db().scalars(query)]


@bp.get("/doctors")
def list_doctors():
    return out(_doctors(request.args.get("q", "")))


def _check_department(department_id):
    if department_id is not None and not db().get(Department, department_id):
        raise ApiError("Department not found.", 400, "department_id")


@bp.post("/doctors")
def create_doctor():
    body, s = parse(DoctorCreate), db()
    if s.scalar(select(User).where(User.username == body.username)):
        raise ApiError("Username already exists. Please choose another.", 409, "username")
    _check_department(body.department_id)
    user = User(username=body.username, role="doctor", password_hash=hash_password(body.password))
    s.add(user)
    s.flush()
    doc = DoctorProfile(user_id=user.id, **body.model_dump(exclude={"username", "password", "confirm_password"}))
    s.add(doc)
    s.commit()
    _invalidate()
    return out(DoctorOut.of(doc), 201)


@bp.get("/doctors/<int:doctor_id>")
def get_doctor(doctor_id):
    return out(DoctorOut.of(get_or_404(DoctorProfile, doctor_id, "Doctor not found.")))


@bp.put("/doctors/<int:doctor_id>")
def update_doctor(doctor_id):
    doc, body = get_or_404(DoctorProfile, doctor_id, "Doctor not found."), parse(DoctorUpdate)
    _check_department(body.department_id)
    for k, v in body.model_dump().items():
        setattr(doc, k, v)
    db().commit()
    _invalidate()
    return out(DoctorOut.of(doc))


@bp.delete("/doctors/<int:doctor_id>")
def delete_doctor(doctor_id):
    """Removes the doctor with their appointments, treatments, availability and login (v1 behaviour)."""
    s, doc = db(), get_or_404(DoctorProfile, doctor_id, "Doctor not found.")
    for apt in list(doc.appointments):
        s.delete(apt)
    user = doc.user
    s.delete(doc)
    if user:
        s.delete(user)
    s.commit()
    _invalidate()
    return out({"message": "Doctor profile removed."})


@bp.post("/doctors/<int:doctor_id>/blacklist")
def blacklist_doctor(doctor_id):
    doc = get_or_404(DoctorProfile, doctor_id, "Doctor not found.")
    doc.is_blacklisted = parse(BlacklistIn).blacklisted
    db().commit()
    _invalidate()
    return out(DoctorOut.of(doc))


@bp.get("/doctors/<int:doctor_id>/availability")
def doctor_availability(doctor_id):
    return out(AvailabilityOut(**doctor_week_state(db(), get_or_404(DoctorProfile, doctor_id, "Doctor not found."))))


@bp.put("/doctors/<int:doctor_id>/availability")
def set_availability(doctor_id):
    doc = get_or_404(DoctorProfile, doctor_id, "Doctor not found.")
    set_doctor_week(db(), doc, [(x.date, x.slot) for x in parse(AvailabilityIn).slots])
    return out({"message": "Availability updated for the next 7 days."})


# ---------- patients ----------
def _patients(q: str):
    """Search patients by name, ID or contact information (phone / email)."""
    query = select(PatientProfile).order_by(PatientProfile.full_name)
    term = q.strip().lower()
    if term:
        like = f"%{term}%"
        conds = [func.lower(PatientProfile.full_name).like(like), func.lower(PatientProfile.email).like(like),
                 PatientProfile.phone.like(like)]
        if term.lstrip("#").isdigit():
            conds.append(cast(PatientProfile.id, String) == term.lstrip("#"))
        query = query.where(or_(*conds))
    return [PatientOut.of(p) for p in db().scalars(query)]


@bp.get("/patients")
def list_patients():
    return out(_patients(request.args.get("q", "")))


@bp.get("/patients/<int:patient_id>")
def get_patient(patient_id):
    return out(PatientOut.of(get_or_404(PatientProfile, patient_id, "Patient not found.")))


@bp.put("/patients/<int:patient_id>")
def update_patient(patient_id):
    p, body = get_or_404(PatientProfile, patient_id, "Patient not found."), parse(PatientUpdate)
    for k, v in body.model_dump().items():
        setattr(p, k, v)
    db().commit()
    return out(PatientOut.of(p))


@bp.delete("/patients/<int:patient_id>")
def delete_patient(patient_id):
    """v2 fix: also removes the patient's treatments, payments, exports and login account."""
    s, p = db(), get_or_404(PatientProfile, patient_id, "Patient not found.")
    for apt in list(p.appointments):
        s.delete(apt)
    s.execute(delete(ExportJob).where(ExportJob.patient_id == p.id))
    user = p.user
    s.delete(p)
    if user:
        s.delete(user)
    s.commit()
    _invalidate()
    return out({"message": "Patient profile removed."})


@bp.post("/patients/<int:patient_id>/blacklist")
def blacklist_patient(patient_id):
    p = get_or_404(PatientProfile, patient_id, "Patient not found.")
    p.is_blacklisted = parse(BlacklistIn).blacklisted
    db().commit()
    return out(PatientOut.of(p))


@bp.get("/patients/<int:patient_id>/history")
def patient_history(patient_id):
    get_or_404(PatientProfile, patient_id, "Patient not found.")
    q = select(Appointment).where(Appointment.patient_id == patient_id)
    if doctor_id := request.args.get("doctor_id", type=int):
        q = q.where(Appointment.doctor_id == doctor_id)
    q = q.order_by(Appointment.appointment_date.desc(), Appointment.appointment_time.desc())
    return out([AppointmentOut.of(a) for a in db().scalars(q)])


# ---------- appointments ----------
def _appointments(scope="all", status=None, q="", limit=200):
    t = today()
    query = select(Appointment).join(DoctorProfile).join(PatientProfile)
    if scope == "upcoming":
        query = query.where(Appointment.appointment_date >= t, Appointment.status == BOOKED)
        order = (Appointment.appointment_date, Appointment.appointment_time)
    else:
        if scope == "past":
            query = query.where(or_(Appointment.appointment_date < t, Appointment.status != BOOKED))
        order = (Appointment.appointment_date.desc(), Appointment.appointment_time.desc())
    if status:
        query = query.where(Appointment.status == status)
    if q.strip():
        like = f"%{q.strip().lower()}%"
        query = query.where(or_(func.lower(DoctorProfile.full_name).like(like),
                                func.lower(PatientProfile.full_name).like(like)))
    return [AppointmentOut.of(a) for a in db().scalars(query.order_by(*order).limit(min(limit, 500)))]


@bp.get("/appointments")
def list_appointments():
    a = request.args
    return out(_appointments(a.get("scope", "all"), a.get("status") or None, a.get("q", ""), a.get("limit", 200, type=int)))


@bp.post("/appointments/<int:appointment_id>/cancel")
def cancel_appointment(appointment_id):
    apt = get_or_404(Appointment, appointment_id, "Appointment not found.")
    if apt.status != BOOKED:
        raise ApiError("Only booked appointments can be cancelled.")
    apt.status = CANCELLED
    db().commit()
    _invalidate()
    return out(AppointmentOut.of(apt))


@bp.get("/search")
def search():
    """v1 search across doctors, patients and appointments, extended to specialization and contact."""
    q = request.args.get("q", "")
    return out({"doctors": _doctors(q), "patients": _patients(q), "appointments": _appointments("all", None, q, 50)})


# ---------- manual job triggers (the same jobs run on schedule via Celery Beat) ----------
@bp.post("/jobs/<name>")
def run_job(name):
    if name not in ("reminders", "monthly-reports"):
        raise ApiError("Unknown job.", 404)
    if settings.redis_url:
        try:
            from app.worker import daily_reminders_task, monthly_reports_task

            (daily_reminders_task if name == "reminders" else monthly_reports_task).delay()
            return out({"message": "Job queued."})
        except Exception:
            pass
    n = jobs.send_daily_reminders() if name == "reminders" else jobs.send_monthly_reports()
    return out({"message": f"Job finished: {n} processed."})
