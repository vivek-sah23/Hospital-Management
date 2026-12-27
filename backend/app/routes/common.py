"""Shared endpoints: departments, public doctor list, doctor search, doctor detail + week grid, notifications."""
from datetime import date

from flask import Blueprint, request
from sqlalchemy import func, or_, select

from app.core import cache
from app.models import Department, DoctorProfile, Notification
from app.schemas import DepartmentOut, DoctorDetailOut, DoctorOut, NotificationOut, PublicDoctorOut
from app.services.scheduling import free_slot_count, week_grid
from app.web import ApiError, db, get_or_404, me, out, role_required

bp = Blueprint("common", __name__, url_prefix="/api")
ANY = ("admin", "doctor", "patient")


def _departments() -> list[dict]:
    s = db()
    names: dict[int, list[str]] = {}
    for dep_id, name in s.execute(select(DoctorProfile.department_id, DoctorProfile.full_name)
                                  .where(DoctorProfile.is_blacklisted.is_(False)).order_by(DoctorProfile.full_name)):
        names.setdefault(dep_id, []).append(name)
    rows = s.scalars(select(Department).order_by(Department.name)).all()
    return [DepartmentOut(id=d.id, name=d.name, description=d.description, doctor_count=len(names.get(d.id, [])),
                          doctor_names=names.get(d.id, [])).model_dump() for d in rows]


@bp.get("/departments")
def departments():
    """Public: used by the landing page and patient dashboard. Cached."""
    return out(cache.cached("departments", _departments, ttl=600))


@bp.get("/public/doctors")
def public_doctors():
    """Public and read-only: doctors with fee, experience and their open slots this week, for the landing page."""
    s = db()
    result = []
    for d in s.scalars(select(DoctorProfile).where(DoctorProfile.is_blacklisted.is_(False))
                       .order_by(DoctorProfile.full_name)):
        grid = week_grid(s, d)
        nxt = next(({"date": day["date"], "weekday": day["weekday"], "slot": key, "label": c["label"], "range": c["range"]}
                    for day in grid for key, c in day["slots"].items() if c["status"] == "available"), None)
        result.append(PublicDoctorOut(
            id=d.id, full_name=d.full_name, specialization=d.specialization, department_id=d.department_id,
            department=d.department.name if d.department else None, experience_years=d.experience_years or 0,
            consultation_fee=d.consultation_fee or 0, free_slots=free_slot_count(grid), next_slot=nxt,
            week=[{"date": day["date"], "weekday": day["weekday"],
                   **{key: c["status"] for key, c in day["slots"].items()}} for day in grid]))
    return out(result)


@bp.get("/departments/<int:department_id>")
@role_required(*ANY)
def department_detail(department_id):
    s = db()
    dep = get_or_404(Department, department_id, "Department not found.")
    doctors = s.scalars(select(DoctorProfile).where(DoctorProfile.department_id == dep.id,
                                                    DoctorProfile.is_blacklisted.is_(False))
                        .order_by(DoctorProfile.full_name)).all()
    return out({"department": DepartmentOut(id=dep.id, name=dep.name, description=dep.description, doctor_count=len(doctors)),
                "doctors": [DoctorOut.of(d, free_slots=free_slot_count(week_grid(s, d))) for d in doctors]})


@bp.get("/doctors")
@role_required(*ANY)
def search_doctors():
    """Search doctors by name or specialization; filter by department and availability on a date."""
    s = db()
    q = (request.args.get("q") or "").strip().lower()
    department_id = request.args.get("department_id", type=int)
    on = request.args.get("available_on")
    try:
        available_on = date.fromisoformat(on) if on else None
    except ValueError:
        raise ApiError("Invalid date.", 422)
    query = select(DoctorProfile).where(DoctorProfile.is_blacklisted.is_(False))
    if q:
        like = f"%{q}%"
        query = query.where(or_(func.lower(DoctorProfile.full_name).like(like),
                                func.lower(DoctorProfile.specialization).like(like)))
    if department_id:
        query = query.where(DoctorProfile.department_id == department_id)
    result = []
    for d in s.scalars(query.order_by(DoctorProfile.full_name)):
        grid = week_grid(s, d)
        if available_on:
            day = next((x for x in grid if x["date"] == available_on), None)
            if not day or not any(c["status"] == "available" for c in day["slots"].values()):
                continue
        result.append(DoctorOut.of(d, free_slots=free_slot_count(grid)))
    return out(result)


@bp.get("/doctors/<int:doctor_id>")
@role_required(*ANY)
def doctor_detail(doctor_id):
    d = get_or_404(DoctorProfile, doctor_id, "Doctor not found.")
    if d.is_blacklisted and me().role != "admin":
        raise ApiError("This doctor is not available.", 404)
    exclude = request.args.get("exclude_appointment", type=int)
    return out(DoctorDetailOut(doctor=DoctorOut.of(d), week=week_grid(db(), d, exclude_appointment_id=exclude)))


@bp.get("/notifications")
@role_required(*ANY)
def notifications():
    rows = db().scalars(select(Notification).where(Notification.user_id == me().id)
                        .order_by(Notification.created_at.desc()).limit(20)).all()
    return out({"items": [NotificationOut.model_validate(n, from_attributes=True) for n in rows],
                "unread": sum(1 for n in rows if not n.is_read)})


@bp.post("/notifications/read")
@role_required(*ANY)
def mark_read():
    s = db()
    for n in s.scalars(select(Notification).where(Notification.user_id == me().id, Notification.is_read.is_(False))):
        n.is_read = True
    s.commit()
    return out({"ok": True})
