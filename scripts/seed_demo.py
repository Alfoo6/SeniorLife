"""Demo incremental fictícia; mai sobreescriu comptes ni registres existents."""

from datetime import date, timedelta

from sqlalchemy import select
from werkzeug.security import generate_password_hash

from src.app import create_app
from src.app.models import (
    IoTDevice,
    MedicalRecord,
    MedicalVisit,
    MedicationSchedule,
    Patient,
    Prescription,
    PrescriptionRevision,
    Threshold,
    User,
    VitalSign,
)
from src.app.models.enums import Role

from .seed_activities import seed_activities

DEMO_PASSWORD = "SeniorLifeDemo!13"
DEMO_ACCOUNTS = (
    ("metge.a@example.test", Role.DOCTOR, "Joan Soler", "+34930000001", None),
    ("metge.b@example.test", Role.DOCTOR, "Laia Roca", "+34930000002", None),
    ("pacient.a@example.test", Role.PATIENT, "Maria Garcia", None, date(1950, 3, 12)),
    ("pacient.b@example.test", Role.PATIENT, "Pere Vidal", None, date(1948, 8, 21)),
)


def seed_demo(sessions, clock):
    """Una transacció idempotent; col·lisió incompatible → rollback total.

    Els perfils, hashes i estats existents no es modifiquen. Només s'afegeixen
    comptes i assignacions absents amb els rols esperats.
    """
    created = 0
    with sessions.begin() as session:
        users = {}
        for email, role, name, phone, birth_date in DEMO_ACCOUNTS:
            user = session.scalar(select(User).where(User.email == email))
            if user and user.role != role:
                raise ValueError(f"Col·lisió incompatible de rol: {email}")
            if not user:
                user = User(
                    email=email,
                    role=role,
                    name=name,
                    phone=phone,
                    birth_date=birth_date,
                    created_at=clock.now(),
                    password_hash=generate_password_hash(DEMO_PASSWORD),
                )
                session.add(user)
                session.flush()
                created += 1
            users[email] = user
        sign = session.scalar(select(VitalSign).where(VitalSign.code == "CARDIAC"))
        if sign and sign.unit != "bpm":
            raise ValueError("Col·lisió incompatible de constant cardíaca")
        if not sign:
            sign = VitalSign(code="CARDIAC", unit="bpm", integer_only=False, domain_min=0)
            session.add(sign)
            session.flush()
        for suffix in ("a", "b"):
            user = users[f"pacient.{suffix}@example.test"]
            doctor = users[f"metge.{suffix}@example.test"]
            patient = session.scalar(select(Patient).where(Patient.user_id == user.id))
            if patient and patient.doctor_id != doctor.id:
                raise ValueError(f"Col·lisió incompatible d'assignació: {user.email}")
            if not patient:
                patient = Patient(user_id=user.id, doctor_id=doctor.id)
                session.add(patient)
                session.flush()
            if not session.scalar(select(IoTDevice.id).where(IoTDevice.patient_id == patient.id)):
                session.add(
                    IoTDevice(
                        patient_id=patient.id,
                        serial=f"DEMO-{patient.id}",
                        name="Rellotge simulat",
                        connection_status="CONNECTED",
                    )
                )
            record = session.scalar(
                select(MedicalRecord).where(MedicalRecord.patient_id == patient.id)
            )
            if not record:
                record = MedicalRecord(patient_id=patient.id)
                session.add(record)
                if suffix == "b":
                    now = clock.now()
                    record.status = "VALIDATED"
                    record.diseases = "Antecedents ficticis de demostració"
                    record.declared_medication = "Lunèvia (fictici)"
                    record.planned_visit_at = now + timedelta(days=1)
                    record.submitted_at = record.validated_at = now
                    record.validated_by_id = doctor.id
                    record.data_reviewed = record.medication_reviewed = True
                    session.flush()
                    session.add(
                        MedicalVisit(
                            record_id=record.id,
                            doctor_id=doctor.id,
                            scheduled_at=record.planned_visit_at,
                            status="COMPLETED",
                            completed_at=now,
                        )
                    )
                    session.add(
                        Threshold(
                            patient_id=patient.id,
                            vital_sign_id=sign.id,
                            minimum=60,
                            maximum=100,
                            risk="LOW",
                        )
                    )
                    prescription = Prescription(
                        patient_id=patient.id, status="ACTIVE", created_at=now
                    )
                    session.add(prescription)
                    session.flush()
                    revision = PrescriptionRevision(
                        prescription_id=prescription.id,
                        revision_number=1,
                        name="Lunèvia (fictici)",
                        dose=1,
                        dose_unit="unitat fictícia",
                        valid_from=now,
                    )
                    session.add(revision)
                    session.flush()
                    session.add_all(
                        [
                            MedicationSchedule(revision_id=revision.id, minute_of_day=minute)
                            for minute in (8 * 60, 20 * 60)
                        ]
                    )
        seed_activities(session, clock)
        session.flush()
    return created


if __name__ == "__main__":
    from .seed_clinical import seed_clinical_samples
    from .seed_social import seed_social

    app = create_app()
    services = app.extensions["seniorlife"]
    count = seed_demo(services["sessions"], services["clock"])
    count += seed_clinical_samples(services["sessions"], services["clock"])
    seed_social(services["sessions"], services["clock"])
    print(f"Demo preparada: {count} comptes nous. Les dades existents es conserven.")
