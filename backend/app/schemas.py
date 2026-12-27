"""Pydantic request/response schemas."""
from __future__ import annotations

from datetime import date, datetime
from typing import Literal, Optional

from pydantic import BaseModel, ConfigDict, Field, field_validator, model_validator

from app import models as M

Gender = Literal["male", "female", "other"]
SlotKey = Literal["morning", "evening"]


# ---------- auth ----------
class LoginIn(BaseModel):
    username: str = Field(min_length=1)
    password: str = Field(min_length=1)


class RegisterIn(BaseModel):
    username: str = Field(pattern=r"^[A-Za-z0-9_.]{3,30}$")
    password: str = Field(min_length=6, max_length=128)
    confirm_password: str
    full_name: str = Field(min_length=2, max_length=120)
    age: Optional[int] = Field(default=None, ge=0, le=130)
    gender: Optional[Gender] = None
    phone: Optional[str] = Field(default=None, pattern=r"^[0-9+\- ]{7,20}$")
    email: Optional[str] = Field(default=None, max_length=120)

    @field_validator("full_name")
    @classmethod
    def strip_name(cls, v: str) -> str:
        return v.strip()

    @model_validator(mode="after")
    def passwords_match(self):
        if self.password != self.confirm_password:
            raise ValueError("Passwords do not match.")
        return self


# ---------- outputs ----------
class DepartmentOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    name: str
    description: Optional[str] = None
    doctor_count: int = 0
    doctor_names: list[str] = []


class PublicSlotOut(BaseModel):
    date: date
    weekday: str
    slot: str
    label: str
    range: str


class PublicDayOut(BaseModel):
    date: date
    weekday: str
    morning: str
    evening: str


class PublicDoctorOut(BaseModel):
    """What anyone can see about a doctor, for the landing page. No account details."""
    id: int
    full_name: str
    specialization: str
    department_id: Optional[int]
    department: Optional[str]
    experience_years: int
    consultation_fee: int
    free_slots: int
    next_slot: Optional[PublicSlotOut]
    week: list[PublicDayOut]


class DoctorOut(BaseModel):
    id: int
    user_id: Optional[int]
    username: Optional[str]
    full_name: str
    specialization: str
    experience_years: int
    qualification: Optional[str]
    bio: Optional[str]
    consultation_fee: int
    department_id: Optional[int]
    department: Optional[str]
    is_blacklisted: bool
    free_slots: Optional[int] = None

    @classmethod
    def of(cls, d: M.DoctorProfile, **extra) -> "DoctorOut":
        return cls(
            id=d.id, user_id=d.user_id, username=d.user.username if d.user else None,
            full_name=d.full_name, specialization=d.specialization, experience_years=d.experience_years or 0,
            qualification=d.qualification, bio=d.bio, consultation_fee=d.consultation_fee or 0,
            department_id=d.department_id, department=d.department.name if d.department else None,
            is_blacklisted=d.is_blacklisted, **extra,
        )


class PatientOut(BaseModel):
    id: int
    user_id: Optional[int]
    username: Optional[str]
    full_name: str
    age: Optional[int]
    gender: Optional[str]
    phone: Optional[str]
    email: Optional[str]
    address: Optional[str]
    blood_group: Optional[str]
    is_blacklisted: bool

    @classmethod
    def of(cls, p: M.PatientProfile) -> "PatientOut":
        return cls(
            id=p.id, user_id=p.user_id, username=p.user.username if p.user else None,
            full_name=p.full_name, age=p.age, gender=p.gender, phone=p.phone, email=p.email,
            address=p.address, blood_group=p.blood_group, is_blacklisted=p.is_blacklisted,
        )


class TreatmentOut(BaseModel):
    diagnosis: Optional[str]
    prescription: Optional[str]
    notes: Optional[str]
    next_visit: Optional[date]


class PaymentOut(BaseModel):
    amount: int
    method: str
    reference: str
    paid_at: datetime


class PersonRef(BaseModel):
    id: int
    full_name: str
    specialization: Optional[str] = None
    consultation_fee: Optional[int] = None
    age: Optional[int] = None
    gender: Optional[str] = None
    phone: Optional[str] = None


class AppointmentOut(BaseModel):
    id: int
    date: date
    time: str
    slot: Optional[str]
    slot_label: Optional[str]
    slot_range: Optional[str]
    status: str
    reason: Optional[str]
    department: Optional[str]
    doctor: PersonRef
    patient: PersonRef
    treatment: Optional[TreatmentOut]
    payment: Optional[PaymentOut]

    @classmethod
    def of(cls, a: M.Appointment) -> "AppointmentOut":
        slot = a.slot
        t, p = a.treatment, a.payment
        return cls(
            id=a.id, date=a.appointment_date, time=a.appointment_time.strftime("%H:%M"), slot=slot,
            slot_label=M.SLOTS[slot]["label"] if slot else None,
            slot_range=M.SLOTS[slot]["range"] if slot else None,
            status=a.status, reason=a.reason, department=a.department.name if a.department else None,
            doctor=PersonRef(id=a.doctor.id, full_name=a.doctor.full_name,
                             specialization=a.doctor.specialization,
                             consultation_fee=a.doctor.consultation_fee),
            patient=PersonRef(id=a.patient.id, full_name=a.patient.full_name, age=a.patient.age,
                              gender=a.patient.gender, phone=a.patient.phone),
            treatment=TreatmentOut(diagnosis=t.diagnosis, prescription=t.prescription,
                                   notes=t.notes, next_visit=t.next_visit) if t else None,
            payment=PaymentOut(amount=p.amount, method=p.method, reference=p.reference,
                               paid_at=p.paid_at) if p else None,
        )


class UserOut(BaseModel):
    id: int
    username: str
    role: str
    name: str
    doctor: Optional[DoctorOut] = None
    patient: Optional[PatientOut] = None

    @classmethod
    def of(cls, u: M.User) -> "UserOut":
        return cls(
            id=u.id, username=u.username, role=u.role, name=u.display_name,
            doctor=DoctorOut.of(u.doctor_profile) if u.doctor_profile else None,
            patient=PatientOut.of(u.patient_profile) if u.patient_profile else None,
        )


class TokenOut(BaseModel):
    token: str
    user: UserOut
    message: str


class Message(BaseModel):
    message: str


class SlotCell(BaseModel):
    time: str
    label: str
    range: str
    status: Literal["available", "booked", "unavailable"]


class DayGrid(BaseModel):
    date: date
    weekday: str
    slots: dict[str, SlotCell]


class DoctorDetailOut(BaseModel):
    doctor: DoctorOut
    week: list[DayGrid]


# ---------- admin inputs ----------
class DoctorCreate(BaseModel):
    full_name: str = Field(min_length=2, max_length=120)
    specialization: str = Field(min_length=2, max_length=120)
    experience_years: int = Field(default=0, ge=0, le=70)
    department_id: Optional[int] = None
    qualification: Optional[str] = Field(default=None, max_length=200)
    bio: Optional[str] = None
    consultation_fee: int = Field(default=500, ge=0, le=100000)
    username: str = Field(pattern=r"^[A-Za-z0-9_.]{3,30}$")
    password: str = Field(min_length=6, max_length=128)
    confirm_password: str

    @model_validator(mode="after")
    def passwords_match(self):
        if self.password != self.confirm_password:
            raise ValueError("Passwords do not match.")
        return self


class DoctorUpdate(BaseModel):
    full_name: str = Field(min_length=2, max_length=120)
    specialization: str = Field(min_length=2, max_length=120)
    experience_years: int = Field(default=0, ge=0, le=70)
    department_id: Optional[int] = None
    qualification: Optional[str] = Field(default=None, max_length=200)
    bio: Optional[str] = None
    consultation_fee: int = Field(default=500, ge=0, le=100000)


class PatientUpdate(BaseModel):
    full_name: str = Field(min_length=2, max_length=120)
    age: Optional[int] = Field(default=None, ge=0, le=130)
    gender: Optional[Gender] = None
    phone: Optional[str] = Field(default=None, pattern=r"^[0-9+\- ]{7,20}$")
    email: Optional[str] = Field(default=None, max_length=120)
    address: Optional[str] = Field(default=None, max_length=255)
    blood_group: Optional[str] = Field(default=None, max_length=5)


class BlacklistIn(BaseModel):
    blacklisted: bool = True


# ---------- doctor / patient inputs ----------
class SlotSelection(BaseModel):
    date: date
    slot: SlotKey


class AvailabilityIn(BaseModel):
    slots: list[SlotSelection]


class AvailabilityOut(BaseModel):
    days: list[date]
    selected: dict[str, dict[str, bool]]
    booked: dict[str, dict[str, bool]]


class TreatmentIn(BaseModel):
    action: Literal["complete", "cancel"]
    diagnosis: Optional[str] = None
    prescription: Optional[str] = None
    notes: Optional[str] = None
    next_visit: Optional[date] = None

    @model_validator(mode="after")
    def diagnosis_required(self):
        if self.action == "complete" and not (self.diagnosis or "").strip():
            raise ValueError("Diagnosis is required to complete the visit.")
        return self


class BookIn(BaseModel):
    doctor_id: int
    date: date
    slot: SlotKey
    reason: Optional[str] = Field(default=None, max_length=255)


class RescheduleIn(BaseModel):
    date: date
    slot: SlotKey


class PaymentIn(BaseModel):
    method: Literal["card", "upi"]
    card_number: Optional[str] = Field(default=None, pattern=r"^[0-9 ]{12,23}$")
    card_name: Optional[str] = None
    expiry: Optional[str] = Field(default=None, pattern=r"^(0[1-9]|1[0-2])/[0-9]{2}$")
    cvv: Optional[str] = Field(default=None, pattern=r"^[0-9]{3,4}$")
    upi_id: Optional[str] = Field(default=None, pattern=r"^[\w.\-]{2,}@[A-Za-z]{2,}$")

    @model_validator(mode="after")
    def method_fields(self):
        if self.method == "card" and not (self.card_number and self.expiry and self.cvv and self.card_name):
            raise ValueError("Please fill in all card details.")
        if self.method == "upi" and not self.upi_id:
            raise ValueError("Please enter your UPI ID.")
        return self


class StatsOut(BaseModel):
    doctor_count: int
    patient_count: int
    appointment_count: int
    upcoming_count: int
    completed_count: int
    cancelled_count: int
    by_department: list[dict]
    by_day: list[dict]


class ExportJobOut(BaseModel):
    id: int
    status: str
    file_name: Optional[str]
    created_at: datetime
    finished_at: Optional[datetime]


class NotificationOut(BaseModel):
    id: int
    message: str
    link: Optional[str]
    is_read: bool
    created_at: datetime
