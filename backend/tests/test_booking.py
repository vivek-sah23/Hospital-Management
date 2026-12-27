from datetime import date, timedelta

TOMORROW = (date.today() + timedelta(days=1)).isoformat()


def open_week(client, dh, *slots):
    r = client.put("/api/doctor/availability", headers=dh, json={"slots": [{"date": d, "slot": s} for d, s in slots]})
    assert r.status_code == 200, r.text


def test_full_visit_flow(client, admin, make_doctor, make_patient):
    doc, dh = make_doctor()
    ph = make_patient()
    open_week(client, dh, (TOMORROW, "morning"))

    grid = client.get(f"/api/doctors/{doc['id']}", headers=ph).json["week"]
    assert grid[1]["slots"]["morning"]["status"] == "available"
    assert grid[1]["slots"]["evening"]["status"] == "unavailable"

    # cannot book unavailable slot
    r = client.post("/api/patient/appointments", headers=ph, json={"doctor_id": doc["id"], "date": TOMORROW, "slot": "evening"})
    assert r.json["detail"] == "This time slot is not available."

    r = client.post("/api/patient/appointments", headers=ph, json={"doctor_id": doc["id"], "date": TOMORROW, "slot": "morning"})
    assert r.status_code == 201, r.text
    apt = r.json

    # double booking blocked
    ph2 = make_patient("bob", "Bob")
    r = client.post("/api/patient/appointments", headers=ph2, json={"doctor_id": doc["id"], "date": TOMORROW, "slot": "morning"})
    assert r.json["detail"] == "This time slot is already booked."

    # doctor sees it, completes with treatment
    dash = client.get("/api/doctor/dashboard", headers=dh).json
    assert dash["upcoming"][0]["id"] == apt["id"] and dash["patients"][0]["full_name"] == "Alice"
    r = client.post(f"/api/doctor/appointments/{apt['id']}/treatment", headers=dh, json={
        "action": "complete", "diagnosis": "Hypertension", "prescription": "Amlodipine 5mg", "notes": "Low salt",
        "next_visit": (date.today() + timedelta(days=30)).isoformat()})
    assert r.json["status"] == "completed"
    assert client.post(f"/api/doctor/appointments/{apt['id']}/treatment", headers=dh, json={"action": "cancel"}).status_code == 400

    hist = client.get("/api/patient/history", headers=ph).json
    assert hist[0]["treatment"]["diagnosis"] == "Hypertension"

    # dummy payment
    r = client.post(f"/api/patient/appointments/{apt['id']}/pay", headers=ph, json={"method": "upi", "upi_id": "alice@okbank"})
    assert r.json["payment"]["amount"] == 500
    assert client.post(f"/api/patient/appointments/{apt['id']}/pay", headers=ph, json={"method": "upi", "upi_id": "alice@okbank"}).status_code == 400

    # CSV export runs inline without Redis
    job = client.post("/api/patient/exports", headers=ph).json
    jobs = client.get("/api/patient/exports", headers=ph).json
    assert jobs[0]["status"] == "done"
    csv_text = client.get(f"/api/patient/exports/{job['id']}/download", headers=ph).text
    assert "Hypertension" in csv_text and "consulting_doctor" in csv_text
    assert client.get("/api/notifications", headers=ph).json["unread"] == 1

    # stats
    stats = client.get("/api/admin/stats", headers=admin).json
    assert stats["completed_count"] == 1 and stats["patient_count"] == 2


def test_reschedule_and_cancel(client, make_doctor, make_patient):
    doc, dh = make_doctor()
    ph = make_patient()
    open_week(client, dh, (TOMORROW, "morning"), (TOMORROW, "evening"))
    apt = client.post("/api/patient/appointments", headers=ph, json={"doctor_id": doc["id"], "date": TOMORROW, "slot": "morning"}).json
    r = client.post(f"/api/patient/appointments/{apt['id']}/reschedule", headers=ph, json={"date": TOMORROW, "slot": "evening"})
    assert r.json["slot"] == "evening"
    grid = client.get(f"/api/doctors/{doc['id']}", headers=ph).json["week"]
    assert grid[1]["slots"]["morning"]["status"] == "available"
    assert grid[1]["slots"]["evening"]["status"] == "booked"
    assert client.post(f"/api/patient/appointments/{apt['id']}/cancel", headers=ph).json["status"] == "cancelled"
    assert client.post(f"/api/patient/appointments/{apt['id']}/cancel", headers=ph).status_code == 400
    # a cancelled block becomes bookable again
    grid = client.get(f"/api/doctors/{doc['id']}", headers=ph).json["week"]
    assert grid[1]["slots"]["evening"]["status"] == "available"


def test_past_and_out_of_window_rejected(client, make_doctor, make_patient):
    doc, dh = make_doctor()
    ph = make_patient()
    past = (date.today() - timedelta(days=1)).isoformat()
    r = client.post("/api/patient/appointments", headers=ph, json={"doctor_id": doc["id"], "date": past, "slot": "morning"})
    assert r.json["detail"] == "Cannot book appointments in the past."


def test_patient_clash_across_doctors(client, make_doctor, make_patient):
    d1, h1 = make_doctor("drone", "Dr One")
    d2, h2 = make_doctor("drtwo", "Dr Two")
    ph = make_patient()
    open_week(client, h1, (TOMORROW, "morning"))
    open_week(client, h2, (TOMORROW, "morning"))
    client.post("/api/patient/appointments", headers=ph, json={"doctor_id": d1["id"], "date": TOMORROW, "slot": "morning"})
    r = client.post("/api/patient/appointments", headers=ph, json={"doctor_id": d2["id"], "date": TOMORROW, "slot": "morning"})
    assert r.json["detail"] == "You already have an appointment at this time."


def test_doctor_cannot_view_unassigned_patient(client, admin, make_doctor, make_patient):
    doc, dh = make_doctor()
    make_patient()
    pid = client.get("/api/admin/patients", headers=admin).json[0]["id"]
    assert client.get(f"/api/doctor/patients/{pid}/history", headers=dh).status_code == 403


def test_search_doctors_by_availability(client, make_doctor, make_patient):
    d1, h1 = make_doctor("drone", "Dr One")
    make_doctor("drtwo", "Dr Two")
    ph = make_patient()
    open_week(client, h1, (TOMORROW, "evening"))
    rows = client.get(f"/api/doctors?available_on={TOMORROW}", headers=ph).json
    assert [r["full_name"] for r in rows] == ["Dr One"]
    assert len(client.get("/api/doctors?q=cardio", headers=ph).json) == 2


def test_delete_patient_removes_login(client, admin, make_doctor, make_patient):
    doc, dh = make_doctor()
    ph = make_patient()
    open_week(client, dh, (TOMORROW, "morning"))
    client.post("/api/patient/appointments", headers=ph, json={"doctor_id": doc["id"], "date": TOMORROW, "slot": "morning"})
    pid = client.get("/api/admin/patients", headers=admin).json[0]["id"]
    assert client.delete(f"/api/admin/patients/{pid}", headers=admin).status_code == 200
    assert client.post("/api/auth/login", json={"username": "alice", "password": "secret1"}).status_code == 401


def test_jobs_run_inline(client, admin, make_doctor, make_patient):
    doc, dh = make_doctor()
    assert "processed" in client.post("/api/admin/jobs/reminders", headers=admin).json["message"]
    assert "processed" in client.post("/api/admin/jobs/monthly-reports", headers=admin).json["message"]
    html = client.get("/api/doctor/report", headers=dh).text
    assert "Monthly activity report" in html
    data = client.get("/api/doctor/report?format=json", headers=dh).json
    assert [x["label"] for x in data["summary"]] == ["Appointments", "Completed", "Cancelled", "Patients"]
    assert isinstance(data["appointments"], list) and data["month_label"]
