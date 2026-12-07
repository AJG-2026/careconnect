from fastapi import FastAPI, Depends, HTTPException
from sqlalchemy import text, select
from sqlalchemy.orm import Session

from database import engine, get_db
from models import Patient, User
from schemas import PatientCreate, PatientUpdate

app = FastAPI(title="CareConnect API")


@app.get("/")
def home():
    return {"message": "Welcome to CareConnect!"}


@app.get("/health")
def health_check():
    return {"status": "healthy"}

@app.get("/db-health")
def database_health():
    with engine.connect() as connection:
        connection.execute(text("SELECT 1"))

    return {"database": "connected"}

@app.get("/patients")
def get_patients(db: Session = Depends(get_db)):
    patients = db.scalars(
    select(Patient).where(Patient.is_active.is_(True))
).all()

    return [
        {
            "patient_id": patient.patient_id,
            "first_name": patient.first_name,
            "last_name": patient.last_name,
            "has_type_2_diabetes": patient.has_type_2_diabetes,
            "has_hypertension": patient.has_hypertension
        }
        for patient in patients
    ]

@app.post("/patients", status_code=201)
def create_patient(patient_data: PatientCreate, db: Session = Depends(get_db)):

    # Check whether this email address is already registered
    existing_user = db.scalar(
        select(User).where(User.user_email_address == patient_data.email)
    )

    if existing_user:
        raise HTTPException(status_code=409, detail="Email already registered")

    # Create the associated user account
    new_user = User(
        user_role="patient",
        user_email_address=patient_data.email,
        user_password_hash="DEV_ONLY_NOT_A_PASSWORD_HASH"
    )

    db.add(new_user)
    db.flush()

    # Create the patient record
    new_patient = Patient(
        user_id=new_user.user_id,
        first_name=patient_data.first_name,
        last_name=patient_data.last_name,
        has_type_2_diabetes=patient_data.has_type_2_diabetes,
        has_hypertension=patient_data.has_hypertension
    )

    db.add(new_patient)
    db.commit()
    db.refresh(new_patient)

    return {
        "patient_id": new_patient.patient_id,
        "first_name": new_patient.first_name,
        "last_name": new_patient.last_name,
        "message": "Patient created successfully"
    }

@app.get("/patients/{patient_id}")
def get_patient(patient_id: int, db: Session = Depends(get_db)):

    patient = db.get(Patient, patient_id)

    if patient is None or not patient.is_active:
        raise HTTPException(status_code=404, detail="Patient not found")

    return {
        "patient_id": patient.patient_id,
        "first_name": patient.first_name,
        "last_name": patient.last_name,
        "has_type_2_diabetes": patient.has_type_2_diabetes,
        "has_hypertension": patient.has_hypertension
    }

@app.patch("/patients/{patient_id}")
def update_patient(
    patient_id: int,
    patient_data: PatientUpdate,
    db: Session = Depends(get_db)
):
    patient = db.get(Patient, patient_id)

    if patient is None or not patient.is_active:
        raise HTTPException(status_code=404, detail="Patient not found")

    updates = patient_data.model_dump(
        exclude_unset=True,
        exclude_none=True
    )

    for field, value in updates.items():
        setattr(patient, field, value)

    db.commit()
    db.refresh(patient)

    return {
        "patient_id": patient.patient_id,
        "first_name": patient.first_name,
        "last_name": patient.last_name,
        "has_type_2_diabetes": patient.has_type_2_diabetes,
        "has_hypertension": patient.has_hypertension,
        "message": "Patient updated successfully"
    }

@app.delete("/patients/{patient_id}")
def delete_patient(
    patient_id: int,
    db: Session = Depends(get_db)
):
    patient = db.get(Patient, patient_id)

    if patient is None or not patient.is_active:
        raise HTTPException(status_code=404, detail="Patient not found")

    # Soft deletion: preserve the record but mark it inactive
    patient.is_active = False

    db.commit()

    return {
        "patient_id": patient_id,
        "message": "Patient deactivated successfully"
    }