from datetime import datetime, date
from pydantic import BaseModel


class PatientIn(BaseModel):
    full_name: str
    dob: date
    phone: str | None = None


class PatientOut(PatientIn):
    id: int
    model_config = {"from_attributes": True}


class DoctorIn(BaseModel):
    full_name: str
    speciality: str


class DoctorOut(DoctorIn):
    id: int
    model_config = {"from_attributes": True}


class AppointmentIn(BaseModel):
    patient_id: int
    doctor_id: int
    starts_at: datetime
    ends_at: datetime


class AppointmentOut(AppointmentIn):
    id: int
    status: str
    model_config = {"from_attributes": True}
