from sqlalchemy import Integer, String, ForeignKey, Boolean
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship


class Base(DeclarativeBase):
    pass


class User(Base):
    __tablename__ = "users"

    user_id: Mapped[int] = mapped_column(Integer, primary_key=True)
    user_role: Mapped[str] = mapped_column(String(30), nullable=False)
    user_password_hash: Mapped[str] = mapped_column(String(225), nullable=False)
    user_email_address: Mapped[str] = mapped_column(
        String(50), nullable=False, unique=True
    )

    patient = relationship("Patient", back_populates="user", uselist=False)


class Patient(Base):
    __tablename__ = "patients"

    patient_id: Mapped[int] = mapped_column(Integer, primary_key=True)

    user_id: Mapped[int] = mapped_column(
        Integer,
        ForeignKey("users.user_id"),
        unique=True,
        nullable=False
    )

    first_name: Mapped[str] = mapped_column(String(50), nullable=False)
    last_name: Mapped[str] = mapped_column(String(50), nullable=False)

    has_type_2_diabetes: Mapped[bool] = mapped_column(
        Boolean, default=False, nullable=False
    )

    has_hypertension: Mapped[bool] = mapped_column(
        Boolean, default=False, nullable=False
    )

    is_active: Mapped[bool] = mapped_column(
         Boolean,
         nullable=False,
         server_default="1"
     )

    user = relationship("User", back_populates="patient")



