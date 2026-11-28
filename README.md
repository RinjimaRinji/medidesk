# MediDesk – Clinic Appointment & Health Records System

Self-project (Nov 2026 – present). FastAPI + PostgreSQL backend for a small clinic:
patients, doctors, appointments with slot-conflict checks, visit notes, prescriptions,
and an LLM-assisted endpoint that summarizes a patient's history for doctor review.

## Run
    docker compose up -d db
    pip install -r requirements.txt
    uvicorn app.main:app --reload
    # API docs: http://localhost:8000/docs

## Test
    pytest -q

## Plan
- [x] Schema (sql/schema.sql)
- [x] Patients, doctors, appointments APIs
- [ ] Visits and prescriptions APIs
- [ ] LLM summary endpoint (doctor-in-the-loop)
- [ ] Playwright end-to-end tests
- [x] CI on push (GitHub Actions)
