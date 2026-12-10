"""Database models.

Ported from the v1 schema (User, Department, DoctorProfile, PatientProfile,
Appointment, Treatment, Availability) with the extra fields the MAD2 statement
asks for, plus Payment, ExportJob and Notification.
"""
from __future__ import annotations

from datetime import date, datetime, time, timezone
from typing import Optional

from sqlalchemy import ForeignKey, String, Text, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db import Base

# Appointment statuses (same values as v1)
BOOKED, COMPLETED, CANCELLED = "booked", "completed", "cancelled"

# Slot blocks (same as v1): one booking per block per doctor per day
SLOTS: dict[str, dict] = {
    "morning": {"start": time(8, 0), "end": time(12, 0), "label": "Morning", "range": "8:00 AM - 12:00 PM"},
    "evening": {"start": time(16, 0), "end": time(21, 0), "label": "Evening", "range": "4:00 PM - 9:00 PM"},
}


def utcnow() -> datetime:
    return datetime.now(timezone.utc)


class User(Base):
    __tablename__ = "user"

    id: Mapped[int] = mapped_column(primary_key=True)
    username: Mapped[str] = mapped_column(String(80), unique=True, index=True)
    password_hash: Mapped[str] = mapped_column(String(255))
    role: Mapped[str] = mapped_column(String(20))  # admin, doctor, patient
    email: Mapped[Optional[str]] = mapped_column(String(120))
    created_at: Mapped[datetime] = mapped_column(default=utcnow)

    doctor_profile: Mapped[Optional[DoctorProfile]] = relationship(back_populates="user", uselist=False)
    patient_profile: Mapped[Optional[PatientProfile]] = relationship(back_populates="user", uselist=False)
    notifications: Mapped[list[Notification]] = relationship(
        back_populates="user", cascade="all, delete-orphan"
    )

    @property
    def profile(self):
        return self.doctor_profile or self.patient_profile

    @property
    def is_blacklisted(self) -> bool:
        return bool(self.profile and self.profile.is_blacklisted)

    @property
    def display_name(self) -> str:
        return self.profile.full_name if self.profile else self.username


class Department(Base):
    __tablename__ = "department"

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(120), unique=True)
    description: Mapped[Optional[str]] = mapped_column(Text)

    doctors: Mapped[list[DoctorProfile]] = relationship(back_populates="department")


class DoctorProfile(Base):
    __tablename__ = "doctor_profile"

    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[Optional[int]] = mapped_column(ForeignKey("user.id"))
    department_id: Mapped[Optional[int]] = mapped_column(ForeignKey("department.id"))
    full_name: Mapped[str] = mapped_column(String(120))
    specialization: Mapped[str] = mapped_column(String(120))
    experience_years: Mapped[int] = mapped_column(default=0)
    qualification: Mapped[Optional[str]] = mapped_column(String(200))
    bio: Mapped[Optional[str]] = mapped_column(Text)
    consultation_fee: Mapped[int] = mapped_column(default=500)
    is_blacklisted: Mapped[bool] = mapped_column(default=False)

    user: Mapped[Optional[User]] = relationship(back_populates="doctor_profile")
    department: Mapped[Optional[Department]] = relationship(back_populates="doctors")
    appointments: Mapped[list[Appointment]] = relationship(back_populates="doctor")
    availabilities: Mapped[list[Availability]] = relationship(
        back_populates="doctor", cascade="all, delete-orphan"
    )


class PatientProfile(Base):
    __tablename__ = "patient_profile"

    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[Optional[int]] = mapped_column(ForeignKey("user.id"))
    full_name: Mapped[str] = mapped_column(String(120))
    age: Mapped[Optional[int]]
    gender: Mapped[Optional[str]] = mapped_column(String(20))
    phone: Mapped[Optional[str]] = mapped_column(String(20))
    email: Mapped[Optional[str]] = mapped_column(String(120))
    address: Mapped[Optional[str]] = mapped_column(String(255))
    blood_group: Mapped[Optional[str]] = mapped_column(String(5))
    is_blacklisted: Mapped[bool] = mapped_column(default=False)

    user: Mapped[Optional[User]] = relationship(back_populates="patient_profile")
    appointments: Mapped[list[Appointment]] = relationship(back_populates="patient")


class Appointment(Base):
    __tablename__ = "appointment"

    id: Mapped[int] = mapped_column(primary_key=True)
    patient_id: Mapped[int] = mapped_column(ForeignKey("patient_profile.id"), index=True)
    doctor_id: Mapped[int] = mapped_column(ForeignKey("doctor_profile.id"), index=True)
    department_id: Mapped[Optional[int]] = mapped_column(ForeignKey("department.id"))
    appointment_date: Mapped[date] = mapped_column(index=True)
    appointment_time: Mapped[time]
    status: Mapped[str] = mapped_column(String(20), default=BOOKED)
    reason: Mapped[Optional[str]] = mapped_column(String(255))
    created_at: Mapped[datetime] = mapped_column(default=utcnow)
    updated_at: Mapped[datetime] = mapped_column(default=utcnow, onupdate=utcnow)

    doctor: Mapped[DoctorProfile] = relationship(back_populates="appointments")
    patient: Mapped[PatientProfile] = relationship(back_populates="appointments")
    department: Mapped[Optional[Department]] = relationship()
    treatment: Mapped[Optional[Treatment]] = relationship(
        back_populates="appointment", uselist=False, cascade="all, delete-orphan"
    )
    payment: Mapped[Optional[Payment]] = relationship(
        back_populates="appointment", uselist=False, cascade="all, delete-orphan"
    )

    @property
    def slot(self) -> Optional[str]:
        for key, s in SLOTS.items():
            if s["start"] <= self.appointment_time < s["end"]:
                return key
        return None


class Treatment(Base):
    __tablename__ = "treatment"

    id: Mapped[int] = mapped_column(primary_key=True)
    appointment_id: Mapped[int] = mapped_column(ForeignKey("appointment.id"), unique=True)
    diagnosis: Mapped[Optional[str]] = mapped_column(Text)
    prescription: Mapped[Optional[str]] = mapped_column(Text)
    notes: Mapped[Optional[str]] = mapped_column(Text)
    next_visit: Mapped[Optional[date]]
    created_at: Mapped[datetime] = mapped_column(default=utcnow)

    appointment: Mapped[Appointment] = relationship(back_populates="treatment")


class Availability(Base):
    __tablename__ = "availability"

    id: Mapped[int] = mapped_column(primary_key=True)
    doctor_id: Mapped[int] = mapped_column(ForeignKey("doctor_profile.id"))
    slot_date: Mapped[date]
    start_time: Mapped[time]
    end_time: Mapped[time]

    doctor: Mapped[DoctorProfile] = relationship(back_populates="availabilities")

    __table_args__ = (
        UniqueConstraint("doctor_id", "slot_date", "start_time", "end_time", name="uq_doctor_slot"),
    )


class Payment(Base):
    """Dummy payment record (MAD2 optional feature). No real money moves."""

    __tablename__ = "payment"

    id: Mapped[int] = mapped_column(primary_key=True)
    appointment_id: Mapped[int] = mapped_column(ForeignKey("appointment.id"), unique=True)
    amount: Mapped[int]
    method: Mapped[str] = mapped_column(String(20))  # card, upi
    reference: Mapped[str] = mapped_column(String(40))
    paid_at: Mapped[datetime] = mapped_column(default=utcnow)

    appointment: Mapped[Appointment] = relationship(back_populates="payment")


class ExportJob(Base):
    __tablename__ = "export_job"

    id: Mapped[int] = mapped_column(primary_key=True)
    patient_id: Mapped[int] = mapped_column(ForeignKey("patient_profile.id"))
    status: Mapped[str] = mapped_column(String(20), default="pending")  # pending, done, failed
    file_name: Mapped[Optional[str]] = mapped_column(String(255))
    created_at: Mapped[datetime] = mapped_column(default=utcnow)
    finished_at: Mapped[Optional[datetime]]


class Notification(Base):
    __tablename__ = "notification"

    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("user.id"))
    message: Mapped[str] = mapped_column(String(255))
    link: Mapped[Optional[str]] = mapped_column(String(255))
    is_read: Mapped[bool] = mapped_column(default=False)
    created_at: Mapped[datetime] = mapped_column(default=utcnow)

    user: Mapped[User] = relationship(back_populates="notifications")
