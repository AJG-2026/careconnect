import time
import statistics
from datetime import date, timedelta

import requests

from fastapi.testclient import TestClient
from sqlalchemy import select
from sqlalchemy.orm import Session

from database import engine
from models import Patient, MedicationDose
from main import app


client = TestClient(app)

dates = {
    "start_date": (date.today() - timedelta(days=30)).isoformat(),
    "end_date": date.today().isoformat()
}


def benchmark(function, repetitions=20):
    # Warm up before measuring
    for _ in range(3):
        function()

    measurements = []

    for _ in range(repetitions):
        start = time.perf_counter()
        function()
        elapsed = (time.perf_counter() - start) * 1000
        measurements.append(elapsed)

    return round(statistics.median(measurements), 3)


with Session(engine) as db:
    patient_id = db.scalar(
        select(Patient.patient_id)
        .where(Patient.is_active.is_(True))
        .limit(1)
    )


def database_benchmark():
    with Session(engine) as db:
        db.scalars(
            select(MedicationDose)
            .where(MedicationDose.patient_id == patient_id)
        ).all()


def api_benchmark():
    response = client.get(
        "/provider/cohort",
        params=dates
    )
    response.raise_for_status()


def alerts_benchmark():
    response = client.get("/provider/alerts")
    response.raise_for_status()


def dashboard_benchmark():
    response = requests.get(
        "http://127.0.0.1:8050",
        timeout=5
    )
    response.raise_for_status()


print("\nCARECONNECT SPRINT 4 PERFORMANCE BENCHMARK")
print("-" * 48)

print(
    "Database medication-dose query:",
    benchmark(database_benchmark),
    "ms"
)

print(
    "Provider cohort API:",
    benchmark(api_benchmark),
    "ms"
)

print(
    "Provider alerts API:",
    benchmark(alerts_benchmark),
    "ms"
)

try:
    print(
        "Dashboard initial HTTP response:",
        benchmark(dashboard_benchmark),
        "ms"
    )
except requests.RequestException:
    print("Dashboard benchmark skipped (server not running).")

print("-" * 48)
print("Measurements are median response times in milliseconds.")