from datetime import datetime

from sqlalchemy import CheckConstraint, ForeignKey, String, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column

from ..extensions import db
from .types import UTCInstant


class Contact(db.Model):
    __tablename__ = "contact"
    __table_args__ = (
        UniqueConstraint("owner_id", "peer_id"),
        CheckConstraint("owner_id != peer_id", name="different_patients"),
        CheckConstraint("removed_at IS NULL OR removed_at >= added_at", name="ordered_dates"),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    owner_id: Mapped[int] = mapped_column(ForeignKey("patient.id"), index=True)
    peer_id: Mapped[int] = mapped_column(ForeignKey("patient.id"))
    added_at: Mapped[datetime] = mapped_column(UTCInstant)
    removed_at: Mapped[datetime | None] = mapped_column(UTCInstant)


class Conversation(db.Model):
    __tablename__ = "conversation"
    __table_args__ = (
        UniqueConstraint("low_id", "high_id"),
        CheckConstraint("low_id < high_id", name="ordered_patients"),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    low_id: Mapped[int] = mapped_column(ForeignKey("patient.id"), index=True)
    high_id: Mapped[int] = mapped_column(ForeignKey("patient.id"), index=True)
    created_at: Mapped[datetime] = mapped_column(UTCInstant)


class Message(db.Model):
    __tablename__ = "message"
    __table_args__ = (
        CheckConstraint("length(trim(body)) >= 1 AND length(body) <= 2000", name="body_length"),
        CheckConstraint("read_at IS NULL OR read_at >= sent_at", name="ordered_dates"),
        UniqueConstraint("conversation_id", "sender_id", "submission_key"),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    conversation_id: Mapped[int] = mapped_column(ForeignKey("conversation.id"), index=True)
    sender_id: Mapped[int] = mapped_column(ForeignKey("patient.id"))
    body: Mapped[str] = mapped_column(String(2000))
    sent_at: Mapped[datetime] = mapped_column(UTCInstant)
    read_at: Mapped[datetime | None] = mapped_column(UTCInstant)
    submission_key: Mapped[str] = mapped_column(String(32))
