from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.config import settings
from app.core.security import hash_password
from app.models import Department, User

DEFAULT_DEPARTMENTS = [
    ("Cardiology", "The Cardiology Department provides comprehensive care for heart-related conditions, offering diagnostics, treatment, and preventive care."),
    ("Neurology", "The Neurology Department specializes in the diagnosis and treatment of disorders affecting the brain, spinal cord, and nervous system."),
    ("Oncology", "The Oncology Department offers multidisciplinary care for patients with cancer, focusing on diagnosis, treatment planning, and supportive therapies."),
    ("Orthopedics", "The Orthopedics Department treats musculoskeletal issues, including bones, joints, ligaments, tendons, and muscles."),
    ("Pediatrics", "The Pediatrics Department delivers comprehensive healthcare for infants, children, and adolescents."),
]


def seed_defaults(db: Session) -> None:
    """Pre-existing single admin + default departments (same as v1)."""
    if not db.scalar(select(User).where(User.role == "admin")):
        db.add(User(username=settings.admin_username, role="admin",
                    password_hash=hash_password(settings.admin_password)))
    existing = {n.lower() for n in db.scalars(select(Department.name))}
    for name, desc in DEFAULT_DEPARTMENTS:
        if name.lower() not in existing:
            db.add(Department(name=name, description=desc))
    db.commit()
