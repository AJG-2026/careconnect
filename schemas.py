from pydantic import BaseModel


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
