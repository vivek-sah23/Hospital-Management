"""Fill the database with demo doctors, patients and appointments.

Usage:  python -m scripts.seed_demo
Logins: doctors  dr.<firstname> / doctor123   patients  <firstname> / patient123
"""
import random
from datetime import date, timedelta

from sqlalchemy import select

from app.core.security import hash_password
from app.db import SessionLocal
from app.main import init_db
from app.models import (BOOKED, CANCELLED, COMPLETED, SLOTS, Appointment, Availability, Department,
                        DoctorProfile, PatientProfile, Treatment, User)

DOCTORS = [
    ("Aarav Mehta", "Cardiology", "Interventional Cardiologist", 14, "MBBS, MD, DM (Cardiology)", 800),
    ("Priya Nair", "Cardiology", "Cardiac Electrophysiologist", 9, "MBBS, MD, DM", 700),
    ("Rohan Gupta", "Neurology", "Neurologist", 11, "MBBS, MD, DM (Neurology)", 750),
    ("Sneha Iyer", "Neurology", "Epileptologist", 7, "MBBS, DNB (Neurology)", 650),
    ("Vikram Rao", "Oncology", "Medical Oncologist", 16, "MBBS, MD, DM (Oncology)", 900),
    ("Ananya Das", "Orthopedics", "Joint Replacement Surgeon", 12, "MBBS, MS (Ortho)", 700),
    ("Karan Singh", "Orthopedics", "Sports Medicine Specialist", 6, "MBBS, DNB (Ortho)", 600),
    ("Meera Pillai", "Pediatrics", "Pediatrician", 10, "MBBS, MD (Pediatrics)", 500),
]
PATIENTS = [("Rahul Sharma", 34, "male"), ("Kavya Reddy", 28, "female"), ("Arjun Verma", 52, "male"),
            ("Isha Kapoor", 41, "female"), ("Neil Joshi", 9, "male"), ("Divya Menon", 63, "female")]
DIAGNOSES = [("Hypertension", "Amlodipine 5 mg once daily"), ("Migraine", "Sumatriptan 50 mg as needed"),
             ("Knee osteoarthritis", "Paracetamol 650 mg, physiotherapy"), ("Viral fever", "Rest, fluids, paracetamol"),
             ("Arrhythmia", "Metoprolol 25 mg twice daily"), ("Lower back pain", "Ibuprofen 400 mg, stretching")]


def run():
    init_db()
    random.seed(7)
    doctor_hash, patient_hash = hash_password("doctor123"), hash_password("patient123")  # hash once, not per user
    with SessionLocal() as db:
        if db.scalar(select(DoctorProfile)):
            print("Demo data already present, skipping.")
            return
        deps = {d.name: d for d in db.scalars(select(Department))}
        doctors = []
        for name, dep, spec, exp, qual, fee in DOCTORS:
            first = name.split()[0].lower()
            u = User(username=f"dr.{first}", role="doctor", email=f"dr.{first}@medicare.local",
                     password_hash=doctor_hash)
            db.add(u); db.flush()
            d = DoctorProfile(user_id=u.id, full_name=name, specialization=spec, experience_years=exp,
                              qualification=qual, consultation_fee=fee, department_id=deps[dep].id,
                              bio=f"{spec} with {exp} years of experience.")
            db.add(d); doctors.append(d)
        patients = []
        for name, age, gender in PATIENTS:
            first = name.split()[0].lower()
            u = User(username=first, role="patient", email=f"{first}@example.com",
                     password_hash=patient_hash)
            db.add(u); db.flush()
            p = PatientProfile(user_id=u.id, full_name=name, age=age, gender=gender, email=u.email,
                               phone=f"98{random.randint(10000000, 99999999)}")
            db.add(p); patients.append(p)
        db.flush()

        t = date.today()
        for d in doctors:  # availability for the coming week
            for i in range(7):
                for key, s in SLOTS.items():
                    if random.random() < 0.65:
                        db.add(Availability(doctor_id=d.id, slot_date=t + timedelta(days=i),
                                            start_time=s["start"], end_time=s["end"]))
        used = set()
        for i in range(-40, 0):  # past visits
            for _ in range(random.randint(0, 2)):
                d, p, key = random.choice(doctors), random.choice(patients), random.choice(list(SLOTS))
                day = t + timedelta(days=i)
                if (d.id, day, key) in used or (p.id, day, key) in used:
                    continue
                used |= {(d.id, day, key), (p.id, day, key)}
                status = COMPLETED if random.random() < 0.85 else CANCELLED
                a = Appointment(patient_id=p.id, doctor_id=d.id, department_id=d.department_id,
                                appointment_date=day, appointment_time=SLOTS[key]["start"], status=status)
                db.add(a); db.flush()
                if status == COMPLETED:
                    diag, rx = random.choice(DIAGNOSES)
                    db.add(Treatment(appointment_id=a.id, diagnosis=diag, prescription=rx,
                                     notes="Review if symptoms persist.",
                                     next_visit=day + timedelta(days=30) if random.random() < 0.5 else None))
        db.flush()
        avail = db.scalars(select(Availability)).all()
        for av in random.sample(avail, min(10, len(avail))):  # upcoming bookings
            p = random.choice(patients)
            key = "morning" if av.start_time == SLOTS["morning"]["start"] else "evening"
            if (av.doctor_id, av.slot_date, key) in used or (p.id, av.slot_date, key) in used:
                continue
            used |= {(av.doctor_id, av.slot_date, key), (p.id, av.slot_date, key)}
            d = db.get(DoctorProfile, av.doctor_id)
            db.add(Appointment(patient_id=p.id, doctor_id=d.id, department_id=d.department_id,
                               appointment_date=av.slot_date, appointment_time=av.start_time, status=BOOKED,
                               reason="Consultation"))
        db.commit()
        print(f"Seeded {len(doctors)} doctors, {len(patients)} patients.")


if __name__ == "__main__":
    run()
