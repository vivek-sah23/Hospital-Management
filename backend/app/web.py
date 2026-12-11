"""Small Flask helpers: request-scoped DB session, JSON errors, auth decorators, Pydantic I/O."""
from functools import wraps
from typing import Any, TypeVar

import jwt
from flask import g, jsonify, request
from pydantic import BaseModel, ValidationError
from sqlalchemy.orm import Session

from app.core.security import decode_token
from app.db import SessionLocal
from app.models import User

T = TypeVar("T", bound=BaseModel)


class ApiError(Exception):
    def __init__(self, message: str, status: int = 400, field: str | None = None):
        super().__init__(message)
        self.message, self.status, self.field = message, status, field


def db() -> Session:
    if "db" not in g:
        g.db = SessionLocal()
    return g.db


def close_db(_exc=None) -> None:
    s = g.pop("db", None)
    if s is not None:
        s.close()


def parse(schema: type[T]) -> T:
    """Validate the JSON body with a Pydantic schema; errors become a 422 with a readable message."""
    try:
        return schema.model_validate(request.get_json(silent=True) or {})
    except ValidationError as e:
        first = e.errors()[0]
        msg = str(first.get("msg", "Invalid input.")).removeprefix("Value error, ")
        field = ".".join(str(p) for p in first.get("loc", [])) or None
        raise ApiError(msg, 422, field)


def out(data: Any, status: int = 200):
    """JSON response from Pydantic models, lists of models or plain dicts."""
    def conv(x):
        if isinstance(x, BaseModel):
            return x.model_dump(mode="json")
        if isinstance(x, list):
            return [conv(i) for i in x]
        if isinstance(x, dict):
            return {k: conv(v) for k, v in x.items()}
        return x
    return jsonify(conv(data)), status


def get_or_404(model, id_: int, message: str = "Not found."):
    obj = db().get(model, id_)
    if not obj:
        raise ApiError(message, 404)
    return obj


def current_user() -> User:
    header = request.headers.get("Authorization", "")
    if not header.startswith("Bearer "):
        raise ApiError("Please log in to continue.", 401)
    try:
        payload = decode_token(header.removeprefix("Bearer "))
    except jwt.ExpiredSignatureError:
        raise ApiError("Your session has expired. Please log in again.", 401)
    except jwt.PyJWTError:
        raise ApiError("Invalid session. Please log in again.", 401)
    user = db().get(User, int(payload["sub"]))
    if not user:
        raise ApiError("Please log in to continue.", 401)
    if user.is_blacklisted:
        raise ApiError("Your account has been blacklisted. Please contact the hospital.", 403)
    return user


def role_required(*roles: str):
    """Same idea as v1's decorator, token based. Passes the logged-in user (or their profile) to the view."""
    def decorator(fn):
        @wraps(fn)
        def wrapper(*args, **kwargs):
            user = current_user()
            if user.role not in roles:
                raise ApiError("You do not have permission to access this page.", 403)
            g.user = user
            return fn(*args, **kwargs)
        return wrapper
    return decorator


def me() -> User:
    return g.user


def my_doctor():
    if not g.user.doctor_profile:
        raise ApiError("Doctor profile not found.", 404)
    return g.user.doctor_profile


def my_patient():
    if not g.user.patient_profile:
        raise ApiError("Patient profile not found.", 404)
    return g.user.patient_profile
