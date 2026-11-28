-- MediDesk schema (PostgreSQL)

CREATE TABLE patients (
    id          SERIAL PRIMARY KEY,
    full_name   VARCHAR(120) NOT NULL,
    dob         DATE NOT NULL,
    phone       VARCHAR(20) UNIQUE,
    created_at  TIMESTAMP NOT NULL DEFAULT NOW()
);

CREATE TABLE doctors (
    id          SERIAL PRIMARY KEY,
    full_name   VARCHAR(120) NOT NULL,
    speciality  VARCHAR(80) NOT NULL
);

CREATE TABLE appointments (
    id          SERIAL PRIMARY KEY,
    patient_id  INT NOT NULL REFERENCES patients(id),
    doctor_id   INT NOT NULL REFERENCES doctors(id),
    starts_at   TIMESTAMP NOT NULL,
    ends_at     TIMESTAMP NOT NULL,
    status      VARCHAR(20) NOT NULL DEFAULT 'booked',
    CHECK (ends_at > starts_at),
    CHECK (status IN ('booked', 'completed', 'cancelled'))
);
CREATE INDEX idx_appt_doctor_time ON appointments (doctor_id, starts_at);

CREATE TABLE visits (
    id              SERIAL PRIMARY KEY,
    appointment_id  INT NOT NULL UNIQUE REFERENCES appointments(id),
    notes           TEXT,
    diagnosis       VARCHAR(255),
    visited_at      TIMESTAMP NOT NULL DEFAULT NOW()
);

CREATE TABLE prescriptions (
    id          SERIAL PRIMARY KEY,
    visit_id    INT NOT NULL REFERENCES visits(id),
    medicine    VARCHAR(120) NOT NULL,
    dosage      VARCHAR(80) NOT NULL,
    days        INT NOT NULL CHECK (days > 0),
    approved_by INT REFERENCES doctors(id)   -- NULL until a doctor approves an LLM draft
);

-- Slot-conflict check: raises if the doctor already has an overlapping booked appointment.
CREATE OR REPLACE FUNCTION check_slot_conflict() RETURNS TRIGGER AS $$
BEGIN
    IF EXISTS (
        SELECT 1 FROM appointments a
        WHERE a.doctor_id = NEW.doctor_id
          AND a.status = 'booked'
          AND a.id <> COALESCE(NEW.id, 0)
          AND a.starts_at < NEW.ends_at
          AND a.ends_at   > NEW.starts_at
    ) THEN
        RAISE EXCEPTION 'Doctor % already has an appointment in this slot', NEW.doctor_id;
    END IF;
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

CREATE TRIGGER trg_slot_conflict
BEFORE INSERT OR UPDATE ON appointments
FOR EACH ROW EXECUTE FUNCTION check_slot_conflict();

-- Patient history view used by the LLM summary endpoint.
CREATE VIEW v_patient_history AS
SELECT p.id AS patient_id, p.full_name, v.visited_at, v.diagnosis, v.notes,
       d.full_name AS doctor, pr.medicine, pr.dosage, pr.days
FROM patients p
JOIN appointments a ON a.patient_id = p.id
JOIN visits v       ON v.appointment_id = a.id
JOIN doctors d      ON d.id = a.doctor_id
LEFT JOIN prescriptions pr ON pr.visit_id = v.id
ORDER BY v.visited_at DESC;
