import pytest
from datetime import date

from sqlalchemy import create_engine
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError

from models import (
    Base,
    User,
    Patient,
    VitalSignRecord,
    CarePlan,
    PrescribedMedication
)


# Create a separate temporary database for each test
@pytest.fixture
def db(tmp_path):
    db_path = (tmp_path / "models_test.db").as_posix()

    engine = create_engine(f"sqlite:///{db_path}")

    Base.metadata.create_all(engine)

    with Session(engine) as session:
        yield session

    engine.dispose()


# Helper function for creating fictional patients
def make_patient(email):
    user = User(
        user_role="patient",
        user_email_address=email,
        user_password_hash="TEST_ONLY_PLACEHOLDER"
    )

    patient = Patient(
        user=user,
        first_name="Test",
        last_name="Patient",
        has_type_2_diabetes=True,
        has_hypertension=False
    )

    return patient


# TEST 1: PATIENT MODEL
def test_patient_model(db):
    patient = make_patient("patient@example.com")

    db.add(patient)
    db.commit()

    # Test instantiation and fields
    assert patient.patient_id is not None
    assert patient.first_name == "Test"
    assert patient.is_active is True

    # Test relationship with User
    assert patient.user.patient is patient

    # Test required-field constraint
    invalid_patient = make_patient("invalid@example.com")
    invalid_patient.first_name = None

    db.add(invalid_patient)

    with pytest.raises(IntegrityError):
        db.commit()

    db.rollback()


# TEST 2: VITAL SIGN MODEL
def test_vital_sign_model(db):
    patient = make_patient("vitals@example.com")

    reading = VitalSignRecord(
        patient=patient,
        vital_type="blood_glucose",
        value=142.0,
        unit="mg/dL",
        meal_context="fasting"
    )

    db.add(reading)
    db.commit()

    # Test instantiation and fields
    assert reading.vital_id is not None
    assert reading.value == 142.0

    # Test relationship with Patient
    assert reading.patient is patient
    assert reading in patient.vital_sign_records

    # Test required-field constraint
    invalid_reading = VitalSignRecord(
        patient=patient,
        vital_type=None,
        value=130.0,
        unit="mg/dL"
    )

    db.add(invalid_reading)

    with pytest.raises(IntegrityError):
        db.commit()

    db.rollback()


# TEST 3: CARE PLAN MODEL
def test_care_plan_model(db):
    patient = make_patient("careplan@example.com")

    plan = CarePlan(
        patient=patient,
        treatment_goals="Monitor blood pressure daily",
        version_number=1,
        review_date=date(2026, 12, 15)
    )

    db.add(plan)
    db.commit()

    # Test instantiation and fields
    assert plan.care_plan_id is not None
    assert plan.version_number == 1

    # Test relationship with Patient
    assert plan.patient is patient
    assert plan in patient.care_plans

    # Test required-field constraint
    invalid_plan = CarePlan(
        patient=patient,
        treatment_goals=None
    )

    db.add(invalid_plan)

    with pytest.raises(IntegrityError):
        db.commit()

    db.rollback()


# TEST 4: PRESCRIBED MEDICATION MODEL
def test_medication_model(db):
    patient = make_patient("medication@example.com")

    plan = CarePlan(
        patient=patient,
        treatment_goals="Maintain healthy glucose levels"
    )

    medication = PrescribedMedication(
        care_plan=plan,
        drug_name="Example Medication",
        dosage="5 mg",
        frequency="Daily",
        route="Oral",
        start_date=date(2026, 12, 8)
    )

    db.add(medication)
    db.commit()

    # Test instantiation and fields
    assert medication.prescription_id is not None
    assert medication.drug_name == "Example Medication"

    # Test relationship with CarePlan
    assert medication.care_plan is plan
    assert medication in plan.prescribed_medications

    # Test required-field constraint
    invalid_medication = PrescribedMedication(
        care_plan=plan,
        drug_name=None,
        dosage="5 mg",
        frequency="Daily",
        route="Oral",
        start_date=date(2026, 12, 8)
    )

    db.add(invalid_medication)

    with pytest.raises(IntegrityError):
        db.commit()

    db.rollback()