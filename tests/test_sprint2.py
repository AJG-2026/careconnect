import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine, select
from sqlalchemy.orm import Session

from database import get_db
from main import app
from models import Base, Alert


@pytest.fixture
def client_and_engine(tmp_path):
    # Separate temporary database for each test
    db_path = (tmp_path / "sprint2_test.db").as_posix()

    test_engine = create_engine(
        f"sqlite:///{db_path}",
        connect_args={"check_same_thread": False}
    )

    Base.metadata.create_all(test_engine)

    def override_get_db():
        with Session(test_engine) as session:
            yield session

    app.dependency_overrides[get_db] = override_get_db

    try:
        with TestClient(app) as client:
            yield client, test_engine
    finally:
        app.dependency_overrides.clear()
        test_engine.dispose()


def create_test_patient(client, email):
    response = client.post("/patients", json={
        "email": email,
        "first_name": "Test",
        "last_name": "Patient"
    })

    assert response.status_code == 201
    return response.json()["patient_id"]


def create_test_plan(client, patient_id):
    response = client.post("/care-plans", json={
        "patient_id": patient_id,
        "treatment_goals": "Monitor vital signs daily",
        "review_date": "2026-12-20"
    })

    assert response.status_code == 201
    return response.json()["care_plan_id"]


def create_test_prescription(client, plan_id):
    response = client.post("/prescriptions", json={
        "care_plan_id": plan_id,
        "drug_name": "Fictional Test Medication",
        "dosage": "5 mg",
        "frequency": "Twice daily",
        "route": "Oral",
        "start_date": "2026-12-08"
    })

    assert response.status_code == 201
    return response.json()["prescription_id"]


# TEST 1: CARE PLAN CRUD AND VERSIONING

def test_care_plan_crud(client_and_engine):
    client, _ = client_and_engine

    patient_id = create_test_patient(
        client, "careplan.test@example.com"
    )

    plan_id = create_test_plan(client, patient_id)

    # Retrieve care plan
    response = client.get(f"/care-plans/{plan_id}")

    assert response.status_code == 200
    assert response.json()["patient_id"] == patient_id

    # Update care plan
    response = client.patch(
        f"/care-plans/{plan_id}",
        json={"treatment_goals": "Monitor twice daily"}
    )

    assert response.status_code == 200
    assert response.json()["version_number"] == 2

    new_plan_id = response.json()["care_plan_id"]

    # Previous version should be inactive
    response = client.get(f"/care-plans/{plan_id}")
    assert response.status_code == 404

    # New version should be accessible
    response = client.get(f"/care-plans/{new_plan_id}")
    assert response.status_code == 200

    # Soft delete new version
    response = client.delete(f"/care-plans/{new_plan_id}")
    assert response.status_code == 200

    response = client.get(f"/care-plans/{new_plan_id}")
    assert response.status_code == 404


# TEST 2: MEDICATION RECORDING, HISTORY, AND ADHERENCE

def test_medication_adherence(client_and_engine):
    client, _ = client_and_engine

    patient_id = create_test_patient(
        client, "medication.test@example.com"
    )

    plan_id = create_test_plan(client, patient_id)
    prescription_id = create_test_prescription(client, plan_id)

    # Record one taken dose and one missed dose
    for status, hour in [("taken", "08"), ("missed", "20")]:
        response = client.post("/medication-doses", json={
            "patient_id": patient_id,
            "prescription_id": prescription_id,
            "recorded_status": status,
            "scheduled_time": f"2026-12-08T{hour}:00:00"
        })

        assert response.status_code == 201

    # Retrieve dose history
    response = client.get(
        f"/patients/{patient_id}/medication-doses",
        params={
            "start_date": "2026-12-08",
            "end_date": "2026-12-08"
        }
    )

    assert response.status_code == 200
    assert len(response.json()) == 2

    # Calculate adherence
    response = client.get(
        f"/patients/{patient_id}/adherence",
        params={
            "start_date": "2026-12-08",
            "end_date": "2026-12-08",
            "threshold": 80
        }
    )

    assert response.status_code == 200

    results = response.json()

    assert results["total_doses"] == 2
    assert results["taken_doses"] == 1
    assert results["missed_doses"] == 1
    assert results["adherence_percentage"] == 50.0
    assert results["below_threshold"] is True

    # Invalid dose statuses must be rejected
    response = client.post("/medication-doses", json={
        "patient_id": patient_id,
        "prescription_id": prescription_id,
        "recorded_status": "invalid_status"
    })

    assert response.status_code == 422


# TEST 3: THRESHOLD-BASED ALERTS

def test_adherence_alerts(client_and_engine):
    client, test_engine = client_and_engine

    patient_id = create_test_patient(
        client, "alerts.test@example.com"
    )

    plan_id = create_test_plan(client, patient_id)
    prescription_id = create_test_prescription(client, plan_id)

    for status in ["taken", "missed"]:
        response = client.post("/medication-doses", json={
            "patient_id": patient_id,
            "prescription_id": prescription_id,
            "recorded_status": status,
            "scheduled_time": "2026-12-08T08:00:00"
        })

        assert response.status_code == 201

    # Below-threshold adherence should generate an alert
    response = client.post(
        f"/patients/{patient_id}/adherence-alerts",
        params={
            "start_date": "2026-12-08",
            "end_date": "2026-12-08",
            "threshold": 80
        }
    )

    assert response.status_code == 201
    assert response.json()["alert_created"] is True
    assert response.json()["adherence_percentage"] == 50.0

    # Verify alert was saved in the database
    with Session(test_engine) as db:
        alerts = db.scalars(
            select(Alert).where(Alert.patient_id == patient_id)
        ).all()

        assert len(alerts) == 1
        assert alerts[0].trigger_value == 50.0

    # A threshold of 40% should not generate an alert
    response = client.post(
        f"/patients/{patient_id}/adherence-alerts",
        params={
            "start_date": "2026-12-08",
            "end_date": "2026-12-08",
            "threshold": 40
        }
    )

    assert response.status_code == 200
    assert response.json()["alert_created"] is False