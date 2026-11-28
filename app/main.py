from fastapi import FastAPI, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy import select, and_
from . import models, schemas
from .db import Base, engine, get_db

Base.metadata.create_all(bind=engine)
app = FastAPI(title="MediDesk")


@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/patients", response_model=schemas.PatientOut, status_code=201)
def create_patient(body: schemas.PatientIn, db: Session = Depends(get_db)):
    p = models.Patient(**body.model_dump())
    db.add(p)
    db.commit()
    db.refresh(p)
    return p


@app.get("/patients/{patient_id}", response_model=schemas.PatientOut)
def get_patient(patient_id: int, db: Session = Depends(get_db)):
    p = db.get(models.Patient, patient_id)
    if not p:
        raise HTTPException(404, "patient not found")
    return p


@app.post("/doctors", response_model=schemas.DoctorOut, status_code=201)
def create_doctor(body: schemas.DoctorIn, db: Session = Depends(get_db)):
    d = models.Doctor(**body.model_dump())
    db.add(d)
    db.commit()
    db.refresh(d)
    return d


@app.post("/appointments", response_model=schemas.AppointmentOut, status_code=201)
def book_appointment(body: schemas.AppointmentIn, db: Session = Depends(get_db)):
    if body.ends_at <= body.starts_at:
        raise HTTPException(422, "ends_at must be after starts_at")
    if not db.get(models.Patient, body.patient_id):
        raise HTTPException(404, "patient not found")
    if not db.get(models.Doctor, body.doctor_id):
        raise HTTPException(404, "doctor not found")

    # Application-level slot-conflict check (the PostgreSQL trigger enforces it too).
    clash = db.scalar(
        select(models.Appointment).where(
            and_(
                models.Appointment.doctor_id == body.doctor_id,
                models.Appointment.status == "booked",
                models.Appointment.starts_at < body.ends_at,
                models.Appointment.ends_at > body.starts_at,
            )
        )
    )
    if clash:
        raise HTTPException(409, "doctor already has an appointment in this slot")

    a = models.Appointment(**body.model_dump())
    db.add(a)
    db.commit()
    db.refresh(a)
    return a


@app.get("/appointments/{appt_id}", response_model=schemas.AppointmentOut)
def get_appointment(appt_id: int, db: Session = Depends(get_db)):
    a = db.get(models.Appointment, appt_id)
    if not a:
        raise HTTPException(404, "appointment not found")
    return a
