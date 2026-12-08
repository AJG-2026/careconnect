import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import Session

from database import get_db
from main import app
from models import Base


@pytest.fixture
def client(tmp_path):
    # Use a separate temporary database for testing
    db_path = (tmp_path / "test.db").as_posix()

    test_engine = create_engine(
        f"sqlite:///{db_path}",
        connect_args={"check_same_thread": False}
    )

    Base.metadata.create_all(test_engine)

    def override_get_db():
        with Session(test_engine) as session:
            yield session

    app.dependency_overrides[get_db] = override_get_db

    with TestClient(app) as test_client:
        yield test_client

    app.dependency_overrides.clear()
    test_engine.dispose()


def test_create_and_retrieve_patient(client):
    response = client.post("/patients", json={
        "email": "test.patient@example.com",
        "first_name": "Test",
        "last_name": "Patient",
        "has_type_2_diabetes": True,
        "has_hypertension": False
    })

    assert response.status_code == 201

    patient_id = response.json()["patient_id"]

    response = client.get(f"/patients/{patient_id}")

    assert response.status_code == 200
    assert response.json()["first_name"] == "Test"


def test_update_and_delete_patient(client):
    response = client.post("/patients", json={
        "email": "jane.test@example.com",
        "first_name": "Jane",
        "last_name": "Doe"
    })

    assert response.status_code == 201
    patient_id = response.json()["patient_id"]

    response = client.patch(
        f"/patients/{patient_id}",
        json={"has_hypertension": True}
    )

    assert response.status_code == 200
    assert response.json()["has_hypertension"] is True

    response = client.delete(f"/patients/{patient_id}")

    assert response.status_code == 200

    response = client.get(f"/patients/{patient_id}")

    assert response.status_code == 404


def test_nonexistent_patient(client):
    response = client.get("/patients/999")

    assert response.status_code == 404