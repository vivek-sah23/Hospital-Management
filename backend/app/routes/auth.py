from flask import Blueprint
from sqlalchemy import select

from app.core.security import create_access_token, hash_password, verify_password
from app.models import PatientProfile, User
from app.schemas import LoginIn, RegisterIn, UserOut
from app.web import ApiError, current_user, db, out, parse

bp = Blueprint("auth", __name__, url_prefix="/api/auth")


@bp.post("/login")
def login():
    body = parse(LoginIn)
    user = db().scalar(select(User).where(User.username == body.username.strip()))
    if not user or not verify_password(body.password, user.password_hash):
        raise ApiError("Invalid username or password.", 401)
    if user.is_blacklisted:
        raise ApiError("Your account has been blacklisted. Please contact the hospital.", 403)
    return out({"token": create_access_token(user.id, user.role), "user": UserOut.of(user),
                "message": f"Welcome back, {user.display_name}!"})


@bp.post("/register")
def register():
    """Patient self-registration. Doctors are created by the admin; the admin is seeded."""
    body = parse(RegisterIn)
    s = db()
    if s.scalar(select(User).where(User.username == body.username)):
        raise ApiError("Username already exists. Please choose another.", 409)
    user = User(username=body.username, role="patient", email=body.email, password_hash=hash_password(body.password))
    s.add(user)
    s.flush()
    s.add(PatientProfile(user_id=user.id, full_name=body.full_name, age=body.age, gender=body.gender,
                         phone=body.phone, email=body.email))
    s.commit()
    return out({"message": "Registration successful! Please log in."}, 201)


@bp.get("/me")
def me():
    return out(UserOut.of(current_user()))
