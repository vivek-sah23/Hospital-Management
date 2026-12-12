from tests.conftest import login


def test_seeded_admin_and_departments(client, admin):
    r = client.get("/api/auth/me", headers=admin)
    assert r.json["role"] == "admin"
    deps = client.get("/api/departments").json
    assert [d["name"] for d in deps] == ["Cardiology", "Neurology", "Oncology", "Orthopedics", "Pediatrics"]


def test_register_rules(client):
    base = {"username": "bob", "password": "secret1", "confirm_password": "secret1", "full_name": "Bob"}
    assert client.post("/api/auth/register", json={**base, "confirm_password": "x"}).json["detail"] == "Passwords do not match."
    assert client.post("/api/auth/register", json=base).status_code == 201
    assert client.post("/api/auth/register", json=base).status_code == 409
    assert client.post("/api/auth/login", json={"username": "bob", "password": "nope"}).status_code == 401


def test_role_guards(client, make_patient):
    p = make_patient()
    assert client.get("/api/admin/stats", headers=p).status_code == 403
    assert client.get("/api/doctor/dashboard", headers=p).status_code == 403
    assert client.get("/api/patient/dashboard").status_code == 401


def test_doctor_crud_and_blacklist(client, admin, make_doctor):
    doc, dh = make_doctor()
    assert client.get("/api/doctor/dashboard", headers=dh).status_code == 200
    r = client.put(f"/api/admin/doctors/{doc['id']}", headers=admin, json={
        "full_name": "Dr Smith Jr", "specialization": "Cardiac surgeon", "experience_years": 12, "department_id": 1})
    assert r.json["full_name"] == "Dr Smith Jr"
    assert client.get("/api/admin/doctors?q=surgeon", headers=admin).json[0]["id"] == doc["id"]
    client.post(f"/api/admin/doctors/{doc['id']}/blacklist", headers=admin, json={"blacklisted": True})
    assert client.post("/api/auth/login", json={"username": "drsmith", "password": "secret1"}).status_code == 403
    client.post(f"/api/admin/doctors/{doc['id']}/blacklist", headers=admin, json={"blacklisted": False})
    login(client, "drsmith", "secret1")
    assert client.delete(f"/api/admin/doctors/{doc['id']}", headers=admin).status_code == 200
    assert client.post("/api/auth/login", json={"username": "drsmith", "password": "secret1"}).status_code == 401


def test_patient_search_by_id_and_contact(client, admin, make_patient):
    make_patient()
    rows = client.get("/api/admin/patients?q=98765", headers=admin).json
    assert rows[0]["full_name"] == "Alice"
    pid = rows[0]["id"]
    assert client.get(f"/api/admin/patients?q={pid}", headers=admin).json[0]["id"] == pid


def test_blacklisted_patient_cannot_log_in(client, admin, make_patient):
    make_patient()
    pid = client.get("/api/admin/patients", headers=admin).json[0]["id"]
    client.post(f"/api/admin/patients/{pid}/blacklist", headers=admin, json={"blacklisted": True})
    assert client.post("/api/auth/login", json={"username": "alice", "password": "secret1"}).status_code == 403
