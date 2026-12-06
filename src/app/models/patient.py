import secrets

from sqlalchemy import Boolean, CheckConstraint, ForeignKey, String
from sqlalchemy.orm import Mapped, mapped_column

from ..extensions import db


class Patient(db.Model):
    __tablename__ = "patient"
    __table_args__ = (
        CheckConstraint("user_id != doctor_id", name="different_doctor"),
        CheckConstraint("monitoring_active = 0 OR consent_granted = 1", name="consent_required"),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    contact_code: Mapped[str] = mapped_column(
        String(15),
        unique=True,
        index=True,
        nullable=True,
        default=lambda: "SL-" + secrets.token_hex(6).upper(),
    )
    user_id: Mapped[int] = mapped_column(ForeignKey("user.id"), unique=True)
    doctor_id: Mapped[int] = mapped_column(ForeignKey("user.id"))
    consent_granted: Mapped[bool] = mapped_column(
        Boolean(create_constraint=True, name="consent_boolean"), default=False, server_default="0"
    )
    monitoring_active: Mapped[bool] = mapped_column(
        Boolean(create_constraint=True, name="monitoring_boolean"),
        default=False,
        server_default="0",
    )
