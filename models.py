from sqlalchemy import (
    Integer,
    String,
    ForeignKey,
    Boolean,
    Float,
    DateTime,
    Date,
    Text,
    func
)

from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship


class Base(DeclarativeBase):
    pass


# ============================================================
# USER MODEL
# ============================================================

class User(Base):
    __tablename__ = "users"

    user_id: Mapped[int] = mapped_column(
        Integer,
        primary_key=True
    )

    user_role: Mapped[str] = mapped_column(
        String(30),
        nullable=False
    )

    user_password_hash: Mapped[str] = mapped_column(
        String(225),
        nullable=False
    )

    user_email_address: Mapped[str] = mapped_column(
        String(50),
        nullable=False,
        unique=True
    )

    # One User can have one Patient profile
    patient: Mapped["Patient"] = relationship(
        back_populates="user",
        uselist=False
    )


# ============================================================
# PATIENT MODEL
# ============================================================

class Patient(Base):
    __tablename__ = "patients"

    patient_id: Mapped[int] = mapped_column(
        Integer,
        primary_key=True
    )

    user_id: Mapped[int] = mapped_column(
        Integer,
        ForeignKey("users.user_id"),
        unique=True,
        nullable=False
    )

    first_name: Mapped[str] = mapped_column(
        String(50),
        nullable=False
    )

    last_name: Mapped[str] = mapped_column(
        String(50),
        nullable=False
    )

    has_type_2_diabetes: Mapped[bool] = mapped_column(
        Boolean,
        default=False,
        nullable=False
    )

    has_hypertension: Mapped[bool] = mapped_column(
        Boolean,
        default=False,
        nullable=False
    )

    is_active: Mapped[bool] = mapped_column(
        Boolean,
        nullable=False,
        server_default="1"
    )

    # One-to-one relationship with User
    user: Mapped["User"] = relationship(
        back_populates="patient"
    )

    # One Patient can have many VitalSignRecords
    vital_sign_records: Mapped[list["VitalSignRecord"]] = relationship(
        back_populates="patient"
    )

    # One Patient can have many CarePlans
    care_plans: Mapped[list["CarePlan"]] = relationship(
        back_populates="patient"
    )


# ============================================================
# VITAL SIGN RECORD MODEL
# ============================================================

class VitalSignRecord(Base):
    __tablename__ = "vital_sign_records"

    vital_id: Mapped[int] = mapped_column(
        Integer,
        primary_key=True
    )

    patient_id: Mapped[int] = mapped_column(
        Integer,
        ForeignKey("patients.patient_id"),
        nullable=False
    )

    vital_type: Mapped[str] = mapped_column(
        String(30),
        nullable=False
    )

    value: Mapped[float] = mapped_column(
        Float,
        nullable=False
    )

    unit: Mapped[str] = mapped_column(
        String(20),
        nullable=False
    )

    meal_context: Mapped[str | None] = mapped_column(
        String(20),
        nullable=True
    )

    recorded_timestamp = mapped_column(
        DateTime,
        server_default=func.current_timestamp(),
        nullable=False
    )

    is_active: Mapped[bool] = mapped_column(
        Boolean,
        server_default="1",
        nullable=False
    )

    # Each VitalSignRecord belongs to one Patient
    patient: Mapped["Patient"] = relationship(
        back_populates="vital_sign_records"
    )


# ============================================================
# CARE PLAN MODEL
# ============================================================

class CarePlan(Base):
    __tablename__ = "care_plans"

    care_plan_id: Mapped[int] = mapped_column(
        Integer,
        primary_key=True
    )

    patient_id: Mapped[int] = mapped_column(
        Integer,
        ForeignKey("patients.patient_id"),
        nullable=False
    )

    version_number: Mapped[int] = mapped_column(
        Integer,
        default=1,
        nullable=False
    )

    treatment_goals: Mapped[str] = mapped_column(
        Text,
        nullable=False
    )

    lifestyle_recommendations: Mapped[str | None] = mapped_column(
        Text,
        nullable=True
    )

    review_date = mapped_column(
        Date,
        nullable=True
    )

    created_at = mapped_column(
        DateTime,
        server_default=func.current_timestamp(),
        nullable=False
    )

    is_active: Mapped[bool] = mapped_column(
        Boolean,
        server_default="1",
        nullable=False
    )

    # Each CarePlan belongs to one Patient
    patient: Mapped["Patient"] = relationship(
        back_populates="care_plans"
    )

    # One CarePlan can contain many PrescribedMedications
    prescribed_medications: Mapped[list["PrescribedMedication"]] = relationship(
        back_populates="care_plan"
    )


# ============================================================
# PRESCRIBED MEDICATION MODEL
# ============================================================

class PrescribedMedication(Base):
    __tablename__ = "prescribed_medications"

    prescription_id: Mapped[int] = mapped_column(
        Integer,
        primary_key=True
    )

    care_plan_id: Mapped[int] = mapped_column(
        Integer,
        ForeignKey("care_plans.care_plan_id"),
        nullable=False
    )

    drug_name: Mapped[str] = mapped_column(
        String(100),
        nullable=False
    )

    dosage: Mapped[str] = mapped_column(
        String(50),
        nullable=False
    )

    frequency: Mapped[str] = mapped_column(
        String(50),
        nullable=False
    )

    route: Mapped[str] = mapped_column(
        String(50),
        nullable=False
    )

    start_date = mapped_column(
        Date,
        nullable=False
    )

    end_date = mapped_column(
        Date,
        nullable=True
    )

    is_active: Mapped[bool] = mapped_column(
        Boolean,
        server_default="1",
        nullable=False
    )

    # Each PrescribedMedication belongs to one CarePlan
    care_plan: Mapped["CarePlan"] = relationship(
        back_populates="prescribed_medications"
    )

# ============================================================
# MEDICATION DOSE MODEL
# ============================================================

class MedicationDose(Base):
    __tablename__ = "medication_doses"

    medication_dose_id: Mapped[int] = mapped_column(
        Integer, primary_key=True
    )

    patient_id: Mapped[int] = mapped_column(
        Integer,
        ForeignKey("patients.patient_id"),
        nullable=False
    )

    prescription_id: Mapped[int] = mapped_column(
        Integer,
        ForeignKey("prescribed_medications.prescription_id"),
        nullable=False
    )

    scheduled_time = mapped_column(
        DateTime,
        nullable=True
    )

    recorded_status: Mapped[str] = mapped_column(
        String(30),
        nullable=False
    )

    record_timestamp = mapped_column(
        DateTime,
        server_default=func.current_timestamp(),
        nullable=False
    )

    patient = relationship("Patient")
    prescription = relationship("PrescribedMedication")


# ============================================================
# ALERT MODEL
# ============================================================

class Alert(Base):
    __tablename__ = "alerts"

    alert_id: Mapped[int] = mapped_column(
        Integer, primary_key=True
    )

    patient_id: Mapped[int] = mapped_column(
        Integer,
        ForeignKey("patients.patient_id"),
        nullable=False
    )

    alert_type: Mapped[str] = mapped_column(
        String(30),
        nullable=False
    )

    trigger_value: Mapped[float] = mapped_column(
        Float,
        nullable=False
    )

    threshold_value: Mapped[float] = mapped_column(
        Float,
        nullable=False
    )

    generated_timestamp = mapped_column(
        DateTime,
        server_default=func.current_timestamp(),
        nullable=False
    )

    acknowledged: Mapped[bool] = mapped_column(
        Boolean,
        server_default="0",
        nullable=False
    )

    acknowledged_timestamp = mapped_column(
        DateTime,
        nullable=True
    )

    patient = relationship("Patient")