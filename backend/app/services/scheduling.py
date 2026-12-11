"""Booking and availability rules, kept identical to v1.

- A doctor's week is the next 7 days starting today.
- Each day has two blocks: morning (08:00-12:00) and evening (16:00-21:00).
- A patient books a whole block (appointment time = block start); one booking per block.
"""
from datetime import date, datetime, time, timedelta
from zoneinfo import ZoneInfo

from sqlalchemy import delete, select
from sqlalchemy.orm import Session

from app.models import BOOKED, SLOTS, Appointment, Availability, DoctorProfile, PatientProfile


class BookingError(Exception):
    pass


def now_local() -> datetime:
    from app.core.config import settings

    return datetime.now(ZoneInfo(settings.timezone)).replace(tzinfo=None)


def today() -> date:
    return now_local().date()


def block_passed(d: date, key: str) -> bool:
    """A block that has already ended today can't be booked (v2 addition)."""
    n = now_local()
    return d == n.date() and n.time() >= SLOTS[key]["end"]


def week_days(start: date | None = None) -> list[date]:
    start = start or today()
    return [start + timedelta(days=i) for i in range(7)]


def block_for(t: time) -> str | None:
    for key, s in SLOTS.items():
        if s["start"] <= t < s["end"]:
            return key
    return None


def _empty(days):
    return {d.isoformat(): {k: False for k in SLOTS} for d in days}


def _booked_map(db: Session, doctor_id: int, days, exclude_id: int | None = None):
    booked = _empty(days)
    q = select(Appointment).where(
        Appointment.doctor_id == doctor_id,
        Appointment.appointment_date >= days[0],
        Appointment.appointment_date <= days[-1],
        Appointment.status == BOOKED,
    )
    if exclude_id:
        q = q.where(Appointment.id != exclude_id)
    for apt in db.scalars(q):
        key = block_for(apt.appointment_time)
        if key:
            booked[apt.appointment_date.isoformat()][key] = True
    return booked


def _availability_rows(db: Session, doctor_id: int, days):
    return db.scalars(
        select(Availability).where(
            Availability.doctor_id == doctor_id,
            Availability.slot_date >= days[0],
            Availability.slot_date <= days[-1],
        )
    ).all()


def week_grid(db: Session, doctor: DoctorProfile, exclude_appointment_id: int | None = None) -> list[dict]:
    """Available / booked / unavailable for each day and block over the next 7 days (v1 logic)."""
    days = week_days()
    avail = _empty(days)
    for a in _availability_rows(db, doctor.id, days):
        for key, s in SLOTS.items():
            if a.start_time <= s["start"] and a.end_time >= s["end"]:
                avail[a.slot_date.isoformat()][key] = True
    booked = _booked_map(db, doctor.id, days, exclude_appointment_id)

    grid = []
    for d in days:
        k = d.isoformat()
        grid.append({
            "date": d,
            "weekday": d.strftime("%a"),
            "slots": {
                key: {
                    "time": SLOTS[key]["start"].strftime("%H:%M"),
                    "label": SLOTS[key]["label"],
                    "range": SLOTS[key]["range"],
                    "status": "booked" if booked[k][key] else (
                        "available" if avail[k][key] and not block_passed(d, key) else "unavailable"),
                }
                for key in SLOTS
            },
        })
    return grid


def free_slot_count(grid: list[dict]) -> int:
    return sum(1 for day in grid for s in day["slots"].values() if s["status"] == "available")


def validate_slot(db: Session, doctor: DoctorProfile, patient: PatientProfile, apt_date: date,
                  slot: str, ignore_appointment_id: int | None = None) -> time:
    """Raise BookingError with v1's messages if the slot cannot be booked. Returns the start time."""
    if doctor.is_blacklisted:
        raise BookingError("This doctor is not available.")
    if apt_date < today():
        raise BookingError("Cannot book appointments in the past.")
    if apt_date > week_days()[-1]:
        raise BookingError("Appointments can only be booked within the next 7 days.")
    if slot not in SLOTS:
        raise BookingError("Please select a valid date and time.")
    apt_time = SLOTS[slot]["start"]
    if block_passed(apt_date, slot):
        raise BookingError("This time slot has already passed.")

    available = db.scalar(
        select(Availability).where(
            Availability.doctor_id == doctor.id,
            Availability.slot_date == apt_date,
            Availability.start_time <= apt_time,
            Availability.end_time > apt_time,
        )
    )
    if not available:
        raise BookingError("This time slot is not available.")

    def clash(*conds):
        q = select(Appointment).where(
            Appointment.appointment_date == apt_date,
            Appointment.appointment_time == apt_time,
            Appointment.status == BOOKED,
            *conds,
        )
        if ignore_appointment_id:
            q = q.where(Appointment.id != ignore_appointment_id)
        return db.scalar(q)

    if clash(Appointment.doctor_id == doctor.id):
        raise BookingError("This time slot is already booked.")
    if clash(Appointment.patient_id == patient.id):
        raise BookingError("You already have an appointment at this time.")
    return apt_time


def book(db: Session, doctor: DoctorProfile, patient: PatientProfile, apt_date: date, slot: str,
         reason: str | None = None) -> Appointment:
    apt_time = validate_slot(db, doctor, patient, apt_date, slot)
    apt = Appointment(
        patient_id=patient.id, doctor_id=doctor.id, department_id=doctor.department_id,
        appointment_date=apt_date, appointment_time=apt_time, status=BOOKED, reason=reason,
    )
    db.add(apt)
    db.commit()
    db.refresh(apt)
    return apt


def reschedule(db: Session, apt: Appointment, apt_date: date, slot: str) -> Appointment:
    if apt.status != BOOKED:
        raise BookingError("Only booked appointments can be rescheduled.")
    apt.appointment_time = validate_slot(db, apt.doctor, apt.patient, apt_date, slot, ignore_appointment_id=apt.id)
    apt.appointment_date = apt_date
    db.commit()
    return apt


def doctor_week_state(db: Session, doctor: DoctorProfile) -> dict:
    """Ticked blocks + booked blocks for the doctor's availability editor."""
    days = week_days()
    selected = _empty(days)
    for a in _availability_rows(db, doctor.id, days):
        for key, s in SLOTS.items():
            if a.start_time == s["start"] and a.end_time == s["end"]:
                selected[a.slot_date.isoformat()][key] = True
    return {"days": days, "selected": selected, "booked": _booked_map(db, doctor.id, days)}


def set_doctor_week(db: Session, doctor: DoctorProfile, selections: list[tuple[date, str]]) -> list[str]:
    """Replace the next 7 days of availability.

    v1 behaviour: blocks that already have a booking are skipped. v2 keeps booked
    blocks marked available so the booking stays valid if the patient reschedules.
    Returns a list of selections ignored because they fall outside the 7-day window.
    """
    days = week_days()
    first, last = days[0], days[-1]
    db.execute(
        delete(Availability).where(
            Availability.doctor_id == doctor.id,
            Availability.slot_date >= first,
            Availability.slot_date <= last,
        )
    )
    ignored, seen = [], set()
    for d, key in selections:
        if key not in SLOTS or (d, key) in seen:
            continue
        if not (first <= d <= last):
            ignored.append(f"{d.isoformat()} {SLOTS[key]['label']}")
            continue
        seen.add((d, key))
        s = SLOTS[key]
        db.add(Availability(doctor_id=doctor.id, slot_date=d, start_time=s["start"], end_time=s["end"]))
    db.commit()
    return ignored
