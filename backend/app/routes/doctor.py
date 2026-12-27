from datetime import date, timedelta

from flask import Blueprint, request
from sqlalchemy import func, or_, select

from app.core import cache
from app.models import BOOKED, CANCELLED, COMPLETED, Appointment, PatientProfile, Treatment
from app.schemas import AppointmentOut, AvailabilityIn, AvailabilityOut, PatientOut, TreatmentIn
from app.services.jobs import monthly_report_data, previous_month, render_monthly_report
from app.services.scheduling import doctor_week_state, set_doctor_week, today
from app.web import ApiError, db, get_or_404, my_doctor, out, parse, role_required

bp = Blueprint("doctor", __name__, url_prefix="/api/doctor")


@bp.before_request
@role_required("doctor")
def _only_doctor():
    """Every route in this blueprint requires the doctor role."""


def _own(appointment_id) -> Appointment:
    apt = get_or_404(Appointment, appointment_id, "Appointment not found.")
    if apt.doctor_id != my_doctor().id:
        raise ApiError("You do not have permission to access this appointment.", 403)
    return apt


def _my_patients():
    return db().scalars(select(PatientProfile).join(Appointment).where(Appointment.doctor_id == my_doctor().id)
                        .distinct().order_by(PatientProfile.full_name)).all()


@bp.get("/dashboard")
def dashboard():
    s, doc, t = db(), my_doctor(), today()
    upcoming = s.scalars(select(Appointment).where(Appointment.doctor_id == doc.id, Appointment.appointment_date >= t,
                                                   Appointment.status == BOOKED)
                         .order_by(Appointment.appointment_date, Appointment.appointment_time)).all()
    counts = dict(s.execute(select(Appointment.status, func.count(Appointment.id))
                            .where(Appointment.doctor_id == doc.id).group_by(Appointment.status)).all())
    return out({
        "upcoming": [AppointmentOut.of(a) for a in upcoming],
        "today_count": sum(1 for a in upcoming if a.appointment_date == t),
        "week_count": len(upcoming),
        "completed_count": counts.get(COMPLETED, 0),
        "cancelled_count": counts.get(CANCELLED, 0),
        "patients": [PatientOut.of(p) for p in _my_patients()],
    })


@bp.get("/appointments")
def appointments():
    scope, t = request.args.get("scope", "upcoming"), today()
    q = select(Appointment).where(Appointment.doctor_id == my_doctor().id)
    if scope == "upcoming":
        q = q.where(Appointment.appointment_date >= t, Appointment.status == BOOKED) \
             .order_by(Appointment.appointment_date, Appointment.appointment_time)
    else:
        if scope == "past":
            q = q.where(or_(Appointment.appointment_date < t, Appointment.status != BOOKED))
        q = q.order_by(Appointment.appointment_date.desc(), Appointment.appointment_time.desc())
    return out([AppointmentOut.of(a) for a in db().scalars(q)])


@bp.get("/appointments/<int:appointment_id>")
def appointment(appointment_id):
    return out(AppointmentOut.of(_own(appointment_id)))


@bp.post("/appointments/<int:appointment_id>/treatment")
def update_treatment(appointment_id):
    """Mark completed with diagnosis/prescription/notes, or cancel."""
    s, apt, body = db(), _own(appointment_id), parse(TreatmentIn)
    if body.action == "cancel":
        if apt.status != BOOKED:
            raise ApiError("Only booked appointments can be cancelled.")
        apt.status = CANCELLED
    else:
        if apt.status == CANCELLED:
            raise ApiError("A cancelled appointment cannot be completed.")
        apt.status = COMPLETED
        t = apt.treatment or Treatment(appointment_id=apt.id)
        t.diagnosis = (body.diagnosis or "").strip()
        t.prescription = (body.prescription or "").strip() or None
        t.notes = (body.notes or "").strip() or None
        t.next_visit = body.next_visit
        s.add(t)
    s.commit()
    s.refresh(apt)
    cache.invalidate("admin:stats")
    return out(AppointmentOut.of(apt))


@bp.get("/patients")
def patients():
    return out([PatientOut.of(p) for p in _my_patients()])


@bp.get("/patients/<int:patient_id>/history")
def patient_history(patient_id):
    """Full visit history of an assigned patient (all doctors), for informed consultation."""
    patient = get_or_404(PatientProfile, patient_id, "Patient not found.")
    if patient.id not in {p.id for p in _my_patients()}:
        raise ApiError("This patient is not assigned to you.", 403)
    rows = db().scalars(select(Appointment).where(Appointment.patient_id == patient.id)
                        .order_by(Appointment.appointment_date.desc(), Appointment.appointment_time.desc())).all()
    return out({"patient": PatientOut.of(patient), "appointments": [AppointmentOut.of(a) for a in rows]})


@bp.get("/availability")
def get_availability():
    return out(AvailabilityOut(**doctor_week_state(db(), my_doctor())))


@bp.put("/availability")
def put_availability():
    set_doctor_week(db(), my_doctor(), [(x.date, x.slot) for x in parse(AvailabilityIn).slots])
    return out({"message": "Availability updated successfully for the next 7 days."})


@bp.get("/report")
def monthly_report():
    """The monthly activity report that is emailed on the 1st. ?format=json returns the same data for the app."""
    month = request.args.get("month")
    if month:
        try:
            y, m = map(int, month.split("-"))
            start = date(y, m, 1)
        except ValueError:
            raise ApiError("Month must look like 2026-11.")
        end = (start.replace(day=28) + timedelta(days=4)).replace(day=1) - timedelta(days=1)
    else:
        start, end = previous_month()
    if request.args.get("format") == "json":
        r = monthly_report_data(db(), my_doctor(), start, end)
        return out({"month_label": r["month_label"], "summary": [{"label": k, "value": v} for k, v in r["summary"]],
                    "appointments": [{"id": a.id, "date": a.appointment_date, "patient": a.patient.full_name,
                                      "status": a.status, "diagnosis": a.treatment.diagnosis if a.treatment else None,
                                      "prescription": a.treatment.prescription if a.treatment else None}
                                     for a in r["appointments"]]})
    return render_monthly_report(db(), my_doctor(), start, end), 200, {"Content-Type": "text/html; charset=utf-8"}
