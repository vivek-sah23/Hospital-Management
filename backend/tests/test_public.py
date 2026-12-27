from datetime import date, timedelta

TOMORROW = (date.today() + timedelta(days=1)).isoformat()


def test_public_doctors_show_open_slots_without_login(client, make_doctor, make_patient):
    doc, dh = make_doctor()
    r = client.put("/api/doctor/availability", headers=dh, json={"slots": [{"date": TOMORROW, "slot": "morning"},
                                                                          {"date": TOMORROW, "slot": "evening"}]})
    assert r.status_code == 200, r.text

    r = client.get("/api/public/doctors")
    assert r.status_code == 200
    d = next(x for x in r.json if x["id"] == doc["id"])
    assert d["free_slots"] == 2
    assert d["next_slot"] == {"date": TOMORROW, "weekday": d["week"][1]["weekday"], "slot": "morning",
                              "label": "Morning", "range": "8:00 AM - 12:00 PM"}
    assert d["week"][1]["morning"] == "available" and len(d["week"]) == 7
    # no login details are exposed
    assert "username" not in d and "user_id" not in d

    # a booked slot shows as booked and the next free slot moves on
    ph = make_patient()
    r = client.post("/api/patient/appointments", headers=ph, json={"doctor_id": doc["id"], "date": TOMORROW, "slot": "morning"})
    assert r.status_code == 201, r.text
    d = next(x for x in client.get("/api/public/doctors").json if x["id"] == doc["id"])
    assert d["week"][1]["morning"] == "booked"
    assert d["free_slots"] == 1 and d["next_slot"]["slot"] == "evening"


def test_public_doctors_hide_blacklisted(client, admin, make_doctor):
    doc, _ = make_doctor()
    r = client.post(f"/api/admin/doctors/{doc['id']}/blacklist", headers=admin)
    assert r.status_code in (200, 204), r.text
    assert doc["id"] not in [x["id"] for x in client.get("/api/public/doctors").json]
