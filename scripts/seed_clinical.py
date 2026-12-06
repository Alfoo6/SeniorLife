"""Additive review samples, separate from the four baseline workflow accounts.

Each sample is created once, atomically. An existing account is never repaired,
renamed, re-prescribed, re-consented or given new pending work on a later run.
Names and quantities are invented examples, without medical indications.
"""

from datetime import date, timedelta
from uuid import NAMESPACE_URL, uuid5

from sqlalchemy import select
from werkzeug.security import generate_password_hash

from src.app.factories.alert_factory import AlertFactory
from src.app.interfaces.wearable import SimulationCommand
from src.app.models import (
    ConsentEvent,
    IoTDevice,
    Measurement,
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
from src.app.services.alerts import AlertService
from src.app.services.notifications import InAppNotificationStrategy
from src.app.simulators.manual_wearable import ManualWearableSimulator

from .seed_demo import DEMO_PASSWORD

SAMPLES = (
    ("c", "a", "Carme Ferrer", "VALIDATED"),
    ("d", "b", "Ramon Costa", "VALIDATED"),
    ("e", "a", "Teresa Mir", "PENDING_REVIEW"),
    ("f", "b", "Antoni Pla", "PENDING_TESTS"),
)
TREATMENTS = {
    "c": (("Brisèlia (fictici)", 0.5, "comprimit fictici", (450, 870, 1290)),),
    "d": (
        ("Nuvèlia (fictici)", 2, "comprimits ficticis", (540,)),
        ("Aurèlia (fictici)", 5, "ml ficticis", (780, 1140)),
    ),
    "e": (("Brisèlia (fictici)", 1, "comprimit fictici", (510, 1230)),),
    "f": (("Nuvèlia (fictici)", 2.5, "ml ficticis", (600, 1080)),),
}


def seed_clinical_samples(sessions, clock):
    """One transaction; only new sample patients receive their initial dataset."""
    created = 0
    now = clock.now()
    alerts = AlertService(sessions, clock, AlertFactory(), InAppNotificationStrategy())
    with sessions.begin() as session:
        sign = session.scalar(select(VitalSign).where(VitalSign.code == "CARDIAC"))
        if not sign or sign.unit != "bpm":
            raise ValueError("Prepara primer la demo base amb la constant cardíaca")
        for suffix, doctor_suffix, name, status in SAMPLES:
            doctor = session.scalar(
                select(User).where(User.email == f"metge.{doctor_suffix}@example.test")
            )
            if not doctor or doctor.role != "DOCTOR":
                raise ValueError("Falta el metge de la demo base")
            email = f"pacient.{suffix}@example.test"
            existing = session.scalar(select(User).where(User.email == email))
            if existing:
                if existing.role != "PATIENT":
                    raise ValueError(f"Col·lisió incompatible de rol: {email}")
                # The account itself is the durable seed marker. Even deleted or
                # withdrawn clinical children must never be recreated on restart.
                continue
            user = User(
                email=email,
                name=name,
                role="PATIENT",
                birth_date=date(1949 + created, 5, 14),
                created_at=now,
                password_hash=generate_password_hash(DEMO_PASSWORD),
            )
            session.add(user)
            session.flush()
            patient = Patient(user_id=user.id, doctor_id=doctor.id)
            session.add(patient)
            session.flush()
            approved = status == "VALIDATED"
            record = MedicalRecord(
                patient_id=patient.id,
                status=status,
                diseases="Antecedents ficticis de demostració",
                symptoms="Observacions fictícies per revisar" if not approved else None,
                notes="Cas simulat, sense indicacions mèdiques reals.",
                declared_medication="; ".join(t[0] for t in TREATMENTS[suffix]),
                planned_visit_at=now - timedelta(days=2) if approved else now + timedelta(days=3),
                submitted_at=now - timedelta(days=3),
                validated_at=now - timedelta(days=2) if approved else None,
                validated_by_id=doctor.id if approved else None,
                data_reviewed=approved,
                medication_reviewed=approved,
                tests_request="Aportar la informació fictícia de la visita anterior."
                if status == "PENDING_TESTS"
                else None,
            )
            device = IoTDevice(
                patient_id=patient.id,
                serial=f"REVIEW-{suffix.upper()}",
                name="Rellotge simulat",
                connection_status="CONNECTED",
            )
            threshold = Threshold(
                patient_id=patient.id,
                vital_sign_id=sign.id,
                minimum=60,
                maximum=100,
                risk="MEDIUM" if suffix == "c" else "LOW",
            )
            session.add_all([record, device, threshold])
            session.flush()
            session.add(
                MedicalVisit(
                    record_id=record.id,
                    doctor_id=doctor.id,
                    scheduled_at=record.planned_visit_at,
                    status="COMPLETED" if approved else "SCHEDULED",
                    completed_at=record.planned_visit_at if approved else None,
                )
            )
            for medicine, dose, unit, minutes in TREATMENTS[suffix]:
                prescription = Prescription(
                    patient_id=patient.id,
                    status="ACTIVE" if approved else "PROPOSED",
                    created_at=now - timedelta(days=2),
                )
                session.add(prescription)
                session.flush()
                revision = PrescriptionRevision(
                    prescription_id=prescription.id,
                    revision_number=1,
                    name=medicine,
                    dose=dose,
                    dose_unit=unit,
                    valid_from=record.validated_at,
                )
                session.add(revision)
                session.flush()
                session.add_all(
                    MedicationSchedule(revision_id=revision.id, minute_of_day=minute)
                    for minute in minutes
                )
            for reason, modality in (("GENERAL", "VIDEO"), ("MEDICATION", "IN_PERSON")):
                session.add(
                    MedicalVisit(
                        record_id=record.id,
                        doctor_id=doctor.id,
                        purpose="FOLLOW_UP",
                        status="REQUESTED",
                        reason=reason,
                        modality=modality,
                        requested_at=now,
                        request_note="Sol·licitud fictícia de demostració.",
                    )
                )
            if approved:
                # Historical consent for these NEW fictional cases only. It was
                # withdrawn after the sample measurements; current monitoring is off.
                session.add_all(
                    [
                        ConsentEvent(
                            patient_id=patient.id,
                            action="GRANTED",
                            occurred_at=now - timedelta(days=2),
                        ),
                        ConsentEvent(
                            patient_id=patient.id,
                            action="WITHDRAWN",
                            occurred_at=now,
                        ),
                    ]
                )
                for index, mode in enumerate(("NORMAL", "OUTSIDE", "OUTSIDE")):
                    at = now - timedelta(hours=4 - index)
                    command = SimulationCommand(
                        str(uuid5(NAMESPACE_URL, f"seniorlife:review:{suffix}:{index}")),
                        device.id,
                        sign.id,
                        mode,
                    )
                    event = ManualWearableSimulator().generate(command, sign, threshold, at)
                    measurement = Measurement(
                        event_id=event.event_id,
                        device_id=device.id,
                        vital_sign_id=sign.id,
                        simulation_mode=mode,
                        value=event.value,
                        unit=event.unit,
                        measured_at=at,
                        received_at=at,
                    )
                    session.add(measurement)
                    session.flush()
                    alerts.build_for_measurement(session, measurement, threshold, doctor.id, at)
            created += 1
        session.flush()
    return created
