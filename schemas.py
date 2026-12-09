from pydantic import BaseModel
from datetime import date, datetime
from typing import Literal

class PatientCreate(BaseModel):
    email: str
    first_name: str
    last_name: str
    has_type_2_diabetes: bool = False
    has_hypertension: bool = False

class PatientUpdate(BaseModel):
    first_name: str | None = None
    last_name: str | None = None
    has_type_2_diabetes: bool | None = None
    has_hypertension: bool | None = None
class CarePlanCreate(BaseModel):
    patient_id: int
    treatment_goals: str
    lifestyle_recommendations: str | None = None
    review_date: date | None = None


class CarePlanUpdate(BaseModel):
    treatment_goals: str | None = None
    lifestyle_recommendations: str | None = None
    review_date: date | None = None

class PrescribedMedicationCreate(BaseModel):
    care_plan_id: int
    drug_name: str
    dosage: str
    frequency: str
    route: str
    start_date: date
    end_date: date | None = None


class MedicationDoseCreate(BaseModel):
    patient_id: int
    prescription_id: int
    recorded_status: Literal["taken", "missed", "delayed"]
    scheduled_time: datetime | None = None