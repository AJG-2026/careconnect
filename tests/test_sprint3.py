import pytest
from datetime import date

from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import Session

from database import get_db
from main import app
from models import Base
import dashboard


@pytest.fixture
def client(tmp_path):
    db_path = (tmp_path / "sprint3_test.db").as_posix()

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
        with TestClient(app) as test_client:
            yield test_client
    finally:
        app.dependency_overrides.clear()
        test_engine.dispose()


def connect_dashboard(client, monkeypatch):
    # Route dashboard API requests through the test application
    def test_fetch_api(endpoint, params=None):
        response = client.get(endpoint, params=params)
        response.raise_for_status()
        return response.json()

    monkeypatch.setattr(
        dashboard,
        "fetch_api",
        test_fetch_api
    )


def create_patient(client, email, diabetes=True, hypertension=True):
    response = client.post("/patients", json={
        "email": email,
        "first_name": "Test",
        "last_name": "Patient",
        "has_type_2_diabetes": diabetes,
        "has_hypertension": hypertension
    })

    assert response.status_code == 201
    return response.json()["patient_id"]


def test_risk_engine_to_dashboard(client, monkeypatch):
    connect_dashboard(client, monkeypatch)

    patient_id = create_patient(
        client,
        "sprint3@example.com"
    )

    # Create a care plan
    response = client.post("/care-plans", json={
        "patient_id": patient_id,
        "treatment_goals": "Monitor glucose daily"
    })

    assert response.status_code == 201
    plan_id = response.json()["care_plan_id"]

    # Create a prescription
    response = client.post("/prescriptions", json={
        "care_plan_id": plan_id,
        "drug_name": "Fictional Test Medication",
        "dosage": "5 mg",
        "frequency": "Twice daily",
        "route": "Oral",
        "start_date": date.today().isoformat()
    })

    assert response.status_code == 201
    prescription_id = response.json()["prescription_id"]

    # Record one taken dose and one missed dose
    for status, hour in [("taken", "08"), ("missed", "20")]:
        response = client.post("/medication-doses", json={
            "patient_id": patient_id,
            "prescription_id": prescription_id,
            "recorded_status": status,
            "scheduled_time": f"{date.today().isoformat()}T{hour}:00:00"
        })

        assert response.status_code == 201

    dates = {
        "start_date": date.today().isoformat(),
        "end_date": date.today().isoformat()
    }

    # Verify FastAPI uses the risk engine correctly
    response = client.get(
        f"/patients/{patient_id}/risk",
        params=dates
    )

    assert response.status_code == 200
    assert response.json()["risk_score"] == 4
    assert response.json()["risk_tier"] == "High"

    # Generate an adherence alert
    response = client.post(
        f"/patients/{patient_id}/adherence-alerts",
        params={**dates, "threshold": 80}
    )

    assert response.status_code == 201

    # Verify the dashboard receives the correct cohort information
    patients, summary, options, selected, alerts, status = (
        dashboard.refresh_dashboard(0, None)
    )

    assert len(patients) == 1
    assert patients[0]["risk_tier"] == "High"
    assert patients[0]["adherence_percentage"] == 50.0
    assert patients[0]["active_alert_count"] == 1
    assert selected == patient_id

    # Verify individual patient information appears
    patient_summary, medication_history = (
        dashboard.show_patient_details(patient_id, 0)
    )

    summary_text = [
        child.children
        for child in patient_summary.children
    ]

    assert "Risk Tier: High" in summary_text
    assert "Medication Adherence: 50.0%" in summary_text
    assert len(medication_history.children) == 2

    # Verify an active alert appears in the dashboard
    assert len(alerts.children) == 1


def test_dashboard_refresh(client, monkeypatch):
    connect_dashboard(client, monkeypatch)

    create_patient(
        client,
        "patient1@example.com",
        diabetes=False,
        hypertension=True
    )

    # Initial dashboard update
    patients_before, *_ = dashboard.refresh_dashboard(0, None)

    assert len(patients_before) == 1

    # Simulate a new patient being created through FastAPI
    create_patient(
        client,
        "patient2@example.com",
        diabetes=True,
        hypertension=True
    )

    # Simulate the next automatic dashboard refresh
    patients_after, *_ = dashboard.refresh_dashboard(1, None)

    assert len(patients_after) == 2