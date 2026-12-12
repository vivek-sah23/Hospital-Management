import os
import tempfile

os.environ["DATABASE_URL"] = "sqlite:///:memory:"
os.environ["REDIS_URL"] = ""
os.environ["EXPORT_DIR"] = tempfile.mkdtemp()
os.environ["MAIL_PORT"] = "1"  # nothing listens: email silently fails

import pytest

from app.core import cache
from app.db import Base, engine
from app.main import app, init_db


@pytest.fixture()
def client():
    Base.metadata.drop_all(engine)
    cache.invalidate("")
    init_db()
    app.config["TESTING"] = True
    with app.test_client() as c:
        yield c


def login(client, username, password):
    r = client.post("/api/auth/login", json={"username": username, "password": password})
    assert r.status_code == 200, r.text
    return {"Authorization": f"Bearer {r.json['token']}"}


@pytest.fixture()
def admin(client):
    return login(client, "admin", "admin123")


@pytest.fixture()
def make_doctor(client, admin):
    def _make(username="drsmith", name="Dr Smith", department_id=1):
        r = client.post("/api/admin/doctors", headers=admin, json={
            "full_name": name, "specialization": "Cardiologist", "experience_years": 10,
            "department_id": department_id, "username": username, "password": "secret1",
            "confirm_password": "secret1"})
        assert r.status_code == 201, r.text
        return r.json, login(client, username, "secret1")
    return _make


@pytest.fixture()
def make_patient(client):
    def _make(username="alice", name="Alice", email=None):
        r = client.post("/api/auth/register", json={
            "username": username, "password": "secret1", "confirm_password": "secret1",
            "full_name": name, "age": 30, "phone": "9876543210", "email": email})
        assert r.status_code == 201, r.text
        return login(client, username, "secret1")
    return _make
