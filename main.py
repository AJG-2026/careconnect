from fastapi import FastAPI, Depends, HTTPException, Query, Response
from sqlalchemy import text, select, func
from risk_engine import calculate_risk

from sqlalchemy.orm import Session, contains_eager
from datetime import date, datetime, time, timedelta

from database import engine, get_db
from models import Patient, User, CarePlan, PrescribedMedication, MedicationDose, Alert

from schemas import (
    PatientCreate,
    PatientUpdate,
    CarePlanCreate,
    CarePlanUpdate,
    PrescribedMedicationCreate,
    MedicationDoseCreate
)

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
@app.post("/care-plans", status_code=201)
def create_care_plan(
    plan_data: CarePlanCreate,
    db: Session = Depends(get_db)
):
    # Verify that the patient exists and is active
    patient = db.get(Patient, plan_data.patient_id)

    if patient is None or not patient.is_active:
        raise HTTPException(
            status_code=404,
            detail="Patient not found"
        )

    # Create a care plan for the patient
    new_plan = CarePlan(
        patient_id=plan_data.patient_id,
        treatment_goals=plan_data.treatment_goals,
        lifestyle_recommendations=plan_data.lifestyle_recommendations,
        review_date=plan_data.review_date,
        version_number=1
    )

    db.add(new_plan)
    db.commit()
    db.refresh(new_plan)

    return {
        "care_plan_id": new_plan.care_plan_id,
        "patient_id": new_plan.patient_id,
        "version_number": new_plan.version_number,
        "treatment_goals": new_plan.treatment_goals,
        "review_date": new_plan.review_date,
        "message": "Care plan created successfully"
    }

@app.get("/care-plans/{care_plan_id}")
def get_care_plan(
    care_plan_id: int,
    db: Session = Depends(get_db)
):
    plan = db.get(CarePlan, care_plan_id)

    if plan is None or not plan.is_active:
        raise HTTPException(
            status_code=404,
            detail="Care plan not found"
        )

    return {
        "care_plan_id": plan.care_plan_id,
        "patient_id": plan.patient_id,
        "version_number": plan.version_number,
        "treatment_goals": plan.treatment_goals,
        "lifestyle_recommendations": plan.lifestyle_recommendations,
        "review_date": plan.review_date,
        "is_active": plan.is_active
    }

@app.patch("/care-plans/{care_plan_id}")
def update_care_plan(
    care_plan_id: int,
    plan_data: CarePlanUpdate,
    db: Session = Depends(get_db)
):
    old_plan = db.get(CarePlan, care_plan_id)

    if old_plan is None or not old_plan.is_active:
        raise HTTPException(
            status_code=404,
            detail="Care plan not found"
        )

    updates = plan_data.model_dump(
        exclude_unset=True,
        exclude_none=True
    )

    if not updates:
        raise HTTPException(
            status_code=400,
            detail="No changes provided"
        )

    # Create a new version instead of overwriting the old one
    new_plan = CarePlan(
        patient_id=old_plan.patient_id,
        version_number=old_plan.version_number + 1,
        treatment_goals=updates.get(
            "treatment_goals", old_plan.treatment_goals
        ),
        lifestyle_recommendations=updates.get(
            "lifestyle_recommendations",
            old_plan.lifestyle_recommendations
        ),
        review_date=updates.get(
            "review_date", old_plan.review_date
        )
    )

    # Archive the previous version
    old_plan.is_active = False

    db.add(new_plan)
    db.commit()
    db.refresh(new_plan)

    return {
        "care_plan_id": new_plan.care_plan_id,
        "patient_id": new_plan.patient_id,
        "version_number": new_plan.version_number,
        "treatment_goals": new_plan.treatment_goals,
        "message": "New care plan version created successfully"
    }

@app.delete("/care-plans/{care_plan_id}")
def delete_care_plan(
    care_plan_id: int,
    db: Session = Depends(get_db)
):
    plan = db.get(CarePlan, care_plan_id)

    if plan is None or not plan.is_active:
        raise HTTPException(
            status_code=404,
            detail="Care plan not found"
        )

    # Soft deletion: deactivate rather than permanently remove
    plan.is_active = False

    db.commit()

    return {
        "care_plan_id": care_plan_id,
        "message": "Care plan deactivated successfully"
    }

@app.post("/prescriptions", status_code=201)
def create_prescription(
    prescription_data: PrescribedMedicationCreate,
    db: Session = Depends(get_db)
):
    # Find the care plan
    care_plan = db.get(CarePlan, prescription_data.care_plan_id)

    if care_plan is None or not care_plan.is_active:
        raise HTTPException(
            status_code=404,
            detail="Active care plan not found"
        )

    # Confirm the patient is still active
    patient = db.get(Patient, care_plan.patient_id)

    if patient is None or not patient.is_active:
        raise HTTPException(
            status_code=404,
            detail="Active patient not found"
        )

    # Validate prescription dates
    if (
        prescription_data.end_date is not None
        and prescription_data.end_date < prescription_data.start_date
    ):
        raise HTTPException(
            status_code=400,
            detail="End date cannot be before start date"
        )

    # Save the prescription
    new_prescription = PrescribedMedication(
        care_plan_id=prescription_data.care_plan_id,
        drug_name=prescription_data.drug_name,
        dosage=prescription_data.dosage,
        frequency=prescription_data.frequency,
        route=prescription_data.route,
        start_date=prescription_data.start_date,
        end_date=prescription_data.end_date
    )

    db.add(new_prescription)
    db.commit()
    db.refresh(new_prescription)

    return {
        "prescription_id": new_prescription.prescription_id,
        "care_plan_id": new_prescription.care_plan_id,
        "patient_id": care_plan.patient_id,
        "drug_name": new_prescription.drug_name,
        "dosage": new_prescription.dosage,
        "frequency": new_prescription.frequency,
        "message": "Prescription created successfully"
    }

@app.post("/medication-doses", status_code=201)
def record_medication_dose(
    dose_data: MedicationDoseCreate,
    db: Session = Depends(get_db)
):
    # Verify that the patient exists and is active
    patient = db.get(Patient, dose_data.patient_id)

    if patient is None or not patient.is_active:
        raise HTTPException(
            status_code=404,
            detail="Active patient not found"
        )

    # Verify that the prescription exists and is active
    prescription = db.get(
        PrescribedMedication,
        dose_data.prescription_id
    )

    if prescription is None or not prescription.is_active:
        raise HTTPException(
            status_code=404,
            detail="Active prescription not found"
        )

    # Confirm the prescription belongs to this patient
    care_plan = db.get(CarePlan, prescription.care_plan_id)

    if (
        care_plan is None
        or not care_plan.is_active
        or care_plan.patient_id != patient.patient_id
    ):
        raise HTTPException(
            status_code=400,
            detail="Prescription does not belong to an active care plan for this patient"
        )

    # Create the medication dose record
    new_dose = MedicationDose(
        patient_id=dose_data.patient_id,
        prescription_id=dose_data.prescription_id,
        recorded_status=dose_data.recorded_status,
        scheduled_time=dose_data.scheduled_time
    )

    db.add(new_dose)
    db.commit()
    db.refresh(new_dose)

    return {
        "medication_dose_id": new_dose.medication_dose_id,
        "patient_id": new_dose.patient_id,
        "prescription_id": new_dose.prescription_id,
        "recorded_status": new_dose.recorded_status,
        "scheduled_time": new_dose.scheduled_time,
        "message": "Medication dose recorded successfully"
    }

@app.get("/patients/{patient_id}/medication-doses")
def get_medication_history(
    patient_id: int,
    start_date: date,
    end_date: date,
    db: Session = Depends(get_db)
):
    # Validate the date range
    if start_date > end_date:
        raise HTTPException(
            status_code=400,
            detail="Start date cannot be after end date"
        )

    # Verify that the patient exists and is active
    patient = db.get(Patient, patient_id)

    if patient is None or not patient.is_active:
        raise HTTPException(
            status_code=404,
            detail="Active patient not found"
        )

    # Use scheduled time, or recording time if no schedule was given
    dose_time = func.coalesce(
        MedicationDose.scheduled_time,
        MedicationDose.record_timestamp
    )

    # Retrieve doses within the requested date range
    doses = db.scalars(
        select(MedicationDose)
        .where(
            MedicationDose.patient_id == patient_id,
            dose_time >= datetime.combine(start_date, time.min),
            dose_time < datetime.combine(
                end_date + timedelta(days=1), time.min
            )
        )
        .order_by(dose_time)
    ).all()

    return [
        {
            "medication_dose_id": dose.medication_dose_id,
            "patient_id": dose.patient_id,
            "prescription_id": dose.prescription_id,
            "recorded_status": dose.recorded_status,
            "scheduled_time": dose.scheduled_time,
            "record_timestamp": dose.record_timestamp
        }
        for dose in doses
    ]

@app.get("/patients/{patient_id}/adherence")
def calculate_adherence(
    patient_id: int,
    start_date: date,
    end_date: date,
    threshold: float = Query(80.0, ge=0, le=100),
    db: Session = Depends(get_db)
):
    # Validate the date range
    if start_date > end_date:
        raise HTTPException(
            status_code=400,
            detail="Start date cannot be after end date"
        )

    # Verify that the patient exists and is active
    patient = db.get(Patient, patient_id)

    if patient is None or not patient.is_active:
        raise HTTPException(
            status_code=404,
            detail="Active patient not found"
        )

    # Determine which timestamp to use
    dose_time = func.coalesce(
        MedicationDose.scheduled_time,
        MedicationDose.record_timestamp
    )

    # Retrieve medication doses within the date range
    doses = db.scalars(
        select(MedicationDose.recorded_status)
        .where(
            MedicationDose.patient_id == patient_id,
            dose_time >= datetime.combine(start_date, time.min),
            dose_time < datetime.combine(
                end_date + timedelta(days=1),
                time.min
            )
        )
    ).all()

    # Count dose statuses
    total_doses = len(doses)

    taken_doses = sum(
        1 for status in doses
        if status == "taken"
    )

    missed_doses = sum(
        1 for status in doses
        if status == "missed"
    )

    delayed_doses = sum(
        1 for status in doses
        if status == "delayed"
    )

    # Calculate percentage, avoiding division by zero
    if total_doses == 0:
        adherence_percentage = None
        below_threshold = False
    else:
        adherence_percentage = round(
            (taken_doses / total_doses) * 100,
            2
        )
        below_threshold = adherence_percentage < threshold

    return {
        "patient_id": patient_id,
        "start_date": start_date,
        "end_date": end_date,
        "total_doses": total_doses,
        "taken_doses": taken_doses,
        "missed_doses": missed_doses,
        "delayed_doses": delayed_doses,
        "adherence_percentage": adherence_percentage,
        "threshold_percentage": threshold,
        "below_threshold": below_threshold
    }

@app.post("/patients/{patient_id}/adherence-alerts")
def generate_adherence_alert(
    patient_id: int,
    start_date: date,
    end_date: date,
    response: Response,
    threshold: float = Query(80.0, ge=0, le=100),
    db: Session = Depends(get_db)
):

    # Use our existing adherence calculation
    results = calculate_adherence(
        patient_id=patient_id,
        start_date=start_date,
        end_date=end_date,
        threshold=threshold,
        db=db
    )

    adherence = results["adherence_percentage"]

    # Do not generate alerts when there are no dose records
    if adherence is None:
        return {
            "alert_created": False,
            "message": "No medication doses recorded"
        }

    # Do not generate an alert when adherence meets the threshold
    if not results["below_threshold"]:
        return {
            "alert_created": False,
            "adherence_percentage": adherence,
            "message": "Adherence meets the required threshold"
        }

    # Generate a new alert
    new_alert = Alert(
        patient_id=patient_id,
        alert_type="medication_adherence",
        trigger_value=adherence,
        threshold_value=threshold
    )

    db.add(new_alert)
    db.commit()
    db.refresh(new_alert)

    response.status_code = 201

    return {
        "alert_created": True,
        "alert_id": new_alert.alert_id,
        "patient_id": patient_id,
        "alert_type": new_alert.alert_type,
        "adherence_percentage": adherence,
        "threshold_percentage": threshold,
        "message": "Low medication adherence alert generated"
    }

@app.get("/patients/{patient_id}/risk")
def get_patient_risk(
    patient_id: int,
    start_date: date,
    end_date: date,
    db: Session = Depends(get_db)
):
    # Retrieve the patient
    patient = db.get(Patient, patient_id)

    if patient is None or not patient.is_active:
        raise HTTPException(
            status_code=404,
            detail="Active patient not found"
        )

    # Calculate medication adherence using our existing endpoint logic
    adherence_results = calculate_adherence(
        patient_id=patient_id,
        start_date=start_date,
        end_date=end_date,
        threshold=80.0,
        db=db
    )

    # Calculate patient risk
    risk_results = calculate_risk(
        has_type_2_diabetes=patient.has_type_2_diabetes,
        has_hypertension=patient.has_hypertension,
        adherence_percentage=adherence_results["adherence_percentage"]
    )

    return {
        "patient_id": patient.patient_id,
        "patient_name": f"{patient.first_name} {patient.last_name}",
        "adherence_percentage": adherence_results["adherence_percentage"],
        **risk_results
    }
@app.get("/provider/cohort")
def get_provider_cohort(
    start_date: date,
    end_date: date,
    db: Session = Depends(get_db)
):
    if start_date > end_date:
        raise HTTPException(
            status_code=400,
            detail="Start date cannot be after end date"
        )

    # Retrieve all active patients
    patients = db.scalars(
        select(Patient).where(Patient.is_active.is_(True))
    ).all()

        # Sprint 4 optimization:
    # Retrieve alert counts for all patients in one database query
    alert_counts = dict(
        db.execute(
            select(
                Alert.patient_id,
                func.count(Alert.alert_id)
            )
            .where(Alert.acknowledged.is_(False))
            .group_by(Alert.patient_id)
        ).all()
    )
    cohort = []

    for patient in patients:
        # Calculate each patient's risk
        risk = get_patient_risk(
            patient_id=patient.patient_id,
            start_date=start_date,
            end_date=end_date,
            db=db
        )

        # Sprint 4 optimization:
        # Use the alert counts retrieved in the grouped query
        alert_count = alert_counts.get(patient.patient_id, 0)

        risk["active_alert_count"] = alert_count
        cohort.append(risk)

    return {
        "patient_count": len(cohort),
        "patients": cohort
    }
@app.get("/provider/alerts")
def get_provider_alerts(db: Session = Depends(get_db)):

    # Retrieve unacknowledged alerts for active patients
    alerts = db.scalars(
        select(Alert)
        .join(Patient, Alert.patient_id == Patient.patient_id)
        .options(contains_eager(Alert.patient))
        .where(
            Alert.acknowledged.is_(False),
            Patient.is_active.is_(True)
        )
        .order_by(Alert.generated_timestamp.desc())
    ).all()

    return [
        {
            "alert_id": alert.alert_id,
            "patient_id": alert.patient_id,
            "patient_name": (
                f"{alert.patient.first_name} "
                f"{alert.patient.last_name}"
            ),
            "alert_type": alert.alert_type,
            "adherence_percentage": alert.trigger_value,
            "threshold_percentage": alert.threshold_value,
            "generated_timestamp": alert.generated_timestamp
        }
        for alert in alerts
    ]