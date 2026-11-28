def test_create_and_get_patient(client):
    r = client.post("/patients", json={"full_name": "Asha Nair", "dob": "1990-05-12", "phone": "9000000001"})
    assert r.status_code == 201
    pid = r.json()["id"]
    r = client.get(f"/patients/{pid}")
    assert r.status_code == 200
    assert r.json()["full_name"] == "Asha Nair"


def test_book_appointment(client):
    pid = client.post("/patients", json={"full_name": "Ravi", "dob": "1985-01-01"}).json()["id"]
    did = client.post("/doctors", json={"full_name": "Dr. Menon", "speciality": "General"}).json()["id"]
    r = client.post("/appointments", json={
        "patient_id": pid, "doctor_id": did,
        "starts_at": "2026-12-01T10:00:00", "ends_at": "2026-12-01T10:30:00",
    })
    assert r.status_code == 201
    assert r.json()["status"] == "booked"


def test_overlapping_slot_is_rejected(client):
    pid = client.post("/patients", json={"full_name": "Ravi", "dob": "1985-01-01"}).json()["id"]
    did = client.post("/doctors", json={"full_name": "Dr. Menon", "speciality": "General"}).json()["id"]
    body = {"patient_id": pid, "doctor_id": did,
            "starts_at": "2026-12-01T10:00:00", "ends_at": "2026-12-01T10:30:00"}
    assert client.post("/appointments", json=body).status_code == 201
    body["starts_at"], body["ends_at"] = "2026-12-01T10:15:00", "2026-12-01T10:45:00"
    r = client.post("/appointments", json=body)
    assert r.status_code == 409
