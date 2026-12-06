"""Cardiac flow, authorization, retries and all-or-nothing SQLite persistence."""

from dataclasses import replace
from datetime import timedelta
from uuid import uuid4

import pytest
from flask_migrate import check, upgrade
from sqlalchemy import event, inspect, select, text
from sqlalchemy.exc import IntegrityError

from src.app import create_app
from src.app.extensions import db
from src.app.interfaces.medical import ThresholdData
from src.app.interfaces.visits import VisitRequestData, VisitResponseData
from src.app.interfaces.wearable import MeasurementEvent, SimulationCommand
from src.app.models import Alert, ConsentEvent, Measurement, Notification
from src.app.services.errors import (
    Conflict,
    Forbidden,
    InvalidData,
    NotFound,
    PreconditionFailed,
)
from tests.historical_data import seed_phase2, snapshot_columns, snapshot_rows
from tests.integration.test_medical_workflow import post, ready


def view(services, ids, suffix="b"):
    return services["queries"].patient_view(ids[f"metge.{suffix}"], ids[f"patient.{suffix}"])


def activate(services, ids):
    service = services["monitoring"]
    service.set_consent(ids["pacient.b"], ids["patient.b"], True)
    service.set_active(ids["pacient.b"], ids["patient.b"], True)
    return view(services, ids)


def command(v, mode="NORMAL", event_id=None):
    return SimulationCommand(event_id or str(uuid4()), v["device"]["id"], v["sign_id"], mode)


def measurement(v, clock, value=80):
    return MeasurementEvent(
        str(uuid4()), v["device"]["id"], v["sign_id"], "NORMAL", value, "bpm", clock.now()
    )


def rows(services):
    with services["sessions"]() as session:
        return {
            t: session.execute(text(f'SELECT * FROM "{t}" ORDER BY id')).all()
            for t in (
                "patient",
                "consent_event",
                "iot_device",
                "measurement",
                "alert",
                "notification",
            )
        }


def test_consent_activation_and_connection_are_independent(services, ids, clock):
    m = services["monitoring"]
    p, actor, doctor = ids["patient.b"], ids["pacient.b"], ids["metge.b"]
    v = view(services, ids)
    assert not v["consent_granted"] and not v["monitoring_active"] and v["device"]["connected"]
    assert not v["measurements"] and not v["alerts"]
    with pytest.raises(PreconditionFailed):
        m.set_active(actor, p, True)
    m.set_consent(actor, p, True)
    m.set_consent(actor, p, True)
    assert not view(services, ids)["monitoring_active"]
    m.set_active(actor, p, True)
    m.set_active(actor, p, True)
    services["measurements"].simulate(doctor, p, command(v, "OUTSIDE"))
    m.set_active(actor, p, False)
    assert view(services, ids)["consent_granted"]
    m.set_active(actor, p, True)
    m.set_connection(doctor, v["device"]["id"], False)
    m.set_connection(doctor, v["device"]["id"], False)
    with pytest.raises(PreconditionFailed):
        m.set_active(actor, p, True)
    m.set_connection(doctor, v["device"]["id"], True)
    assert not view(services, ids)["monitoring_active"]
    m.set_active(actor, p, True)
    m.set_consent(actor, p, False)
    m.set_consent(actor, p, False)
    v = view(services, ids)
    assert not v["monitoring_active"] and not v["consent_granted"]
    assert len(v["measurements"]) == len(v["alerts"]) == 1
    # Existing alerts can still be reviewed after withdrawal.
    services["alerts"].review(doctor, v["alerts"][0]["id"])
    m.set_consent(actor, p, True)
    assert not view(services, ids)["monitoring_active"]
    with services["sessions"]() as session:
        assert [
            e.action for e in session.scalars(select(ConsentEvent).order_by(ConsentEvent.id))
        ] == ["GRANTED", "WITHDRAWN", "GRANTED"]


def test_activation_requires_validated_record_watch_and_cardiac_threshold(services, ids, clock):
    m = services["monitoring"]
    m.set_consent(ids["pacient.a"], ids["patient.a"], True)
    with pytest.raises(PreconditionFailed):
        m.set_active(ids["pacient.a"], ids["patient.a"], True)
    ready(services, ids, clock)
    # Submitted and otherwise ready is still not medical approval.
    with pytest.raises(PreconditionFailed):
        m.set_active(ids["pacient.a"], ids["patient.a"], True)
    services["records"].validate(ids["metge.a"], ids["patient.a"])
    with services["sessions"].begin() as session:
        session.execute(text("DELETE FROM threshold WHERE patient_id=:p"), {"p": ids["patient.a"]})
    with pytest.raises(PreconditionFailed):
        m.set_active(ids["pacient.a"], ids["patient.a"], True)
    v = view(services, ids, "a")
    m.configure_threshold(
        ids["metge.a"], ids["patient.a"], v["sign_id"], ThresholdData(60, 100, "LOW")
    )
    with services["sessions"].begin() as session:
        session.execute(text("DELETE FROM iot_device WHERE patient_id=:p"), {"p": ids["patient.a"]})
    with pytest.raises(PreconditionFailed):
        m.set_active(ids["pacient.a"], ids["patient.a"], True)
    m.set_active(ids["pacient.a"], ids["patient.a"], False)


@pytest.mark.parametrize("guard", ["consent", "active", "connection", "record", "threshold"])
def test_receipt_rechecks_current_guards_including_retries(services, ids, guard):
    v = activate(services, ids)
    c = command(v, "OUTSIDE")
    original = services["measurements"].simulate(ids["metge.b"], ids["patient.b"], c)
    with services["sessions"]() as session:
        e = session.get(Measurement, original.id)
        old_event = MeasurementEvent(
            e.event_id,
            e.device_id,
            e.vital_sign_id,
            e.simulation_mode,
            e.value,
            e.unit,
            e.measured_at,
        )
    m = services["monitoring"]
    if guard == "consent":
        m.set_consent(ids["pacient.b"], ids["patient.b"], False)
    elif guard == "active":
        m.set_active(ids["pacient.b"], ids["patient.b"], False)
    elif guard == "connection":
        m.set_connection(ids["metge.b"], v["device"]["id"], False)
    else:
        with services["sessions"].begin() as session:
            if guard == "threshold":
                session.execute(
                    text("DELETE FROM threshold WHERE patient_id=:p"), {"p": ids["patient.b"]}
                )
            else:
                session.execute(
                    text(
                        "UPDATE medical_record SET status='DRAFT',submitted_at=NULL,"
                        "validated_at=NULL,validated_by_id=NULL WHERE patient_id=:p"
                    ),
                    {"p": ids["patient.b"]},
                )
    before = rows(services)
    for operation in (
        lambda: services["measurements"].simulate(ids["metge.b"], ids["patient.b"], c),
        lambda: services["measurements"].simulate(
            ids["metge.b"], ids["patient.b"], command(v, "OUTSIDE")
        ),
        lambda: services["measurements"].record(ids["metge.b"], old_event),
    ):
        with pytest.raises(PreconditionFailed):
            operation()
    assert rows(services) == before


def test_boundaries_alert_snapshots_and_no_retroactive_evaluation(services, ids, clock):
    v = activate(services, ids)
    s = services["measurements"]
    for value in (60, 100, 80):
        assert not s.record(ids["metge.b"], measurement(v, clock, value)).alert_ids
    result = s.record(ids["metge.b"], measurement(v, clock, 100.001))
    assert len(result.alert_ids) == 1
    with services["sessions"]() as session:
        a = session.get(Alert, result.alert_ids[0])
        assert (a.minimum_snapshot, a.maximum_snapshot, a.value_snapshot, a.risk) == (
            60,
            100,
            100.001,
            "LOW",
        )
        assert a.doctor_recipient_id == ids["metge.b"] and a.status == "PENDING"
        n = session.scalar(select(Notification).where(Notification.alert_id == a.id))
        assert n.channel == "IN_APP" and n.is_simulated and n.recipient_label == "Laia Roca"
    before = rows(services)
    services["monitoring"].configure_threshold(
        ids["metge.b"], ids["patient.b"], v["sign_id"], ThresholdData(10, 20, "HIGH")
    )
    assert rows(services) == before
    result2 = s.record(ids["metge.b"], measurement(v, clock, 80))
    with services["sessions"]() as session:
        assert session.get(Alert, result2.alert_ids[0]).risk == "HIGH"
        assert session.get(Alert, result.alert_ids[0]).maximum_snapshot == 100


def test_manual_modes_retry_conflicts_and_distinct_equal_events(services, ids, clock):
    v = activate(services, ids)
    s = services["measurements"]
    c = command(v)
    result = s.simulate(ids["metge.b"], ids["patient.b"], c)
    assert result.value == 80 and not result.alert_ids and not result.repeated
    clock.value += timedelta(minutes=1)
    services["monitoring"].configure_threshold(
        ids["metge.b"], ids["patient.b"], v["sign_id"], ThresholdData(10, 20, "HIGH")
    )
    repeated = s.simulate(ids["metge.b"], ids["patient.b"], c)
    assert repeated.id == result.id and repeated.value == 80 and repeated.repeated
    with pytest.raises(Conflict):
        s.simulate(ids["metge.b"], ids["patient.b"], replace(c, mode="OUTSIDE"))
    result = s.simulate(ids["metge.b"], ids["patient.b"], command(v, "OUTSIDE"))
    assert result.value < 10 and result.alert_ids
    e = measurement(v, clock, 15)
    first = s.record(ids["metge.b"], e)
    assert s.record(ids["metge.b"], e).repeated
    for changed in (
        replace(e, value=16),
        replace(e, simulation_mode="OUTSIDE"),
        replace(e, measured_at=e.measured_at - timedelta(seconds=1)),
    ):
        with pytest.raises(Conflict):
            s.record(ids["metge.b"], changed)
    second = s.record(ids["metge.b"], replace(e, event_id=str(uuid4())))
    assert first.id != second.id


@pytest.mark.parametrize(
    "changes",
    [
        {"value": float("nan")},
        {"value": float("inf")},
        {"value": -1},
        {"value": 0},
        {"value": True},
        {"unit": "BPM"},
        {"event_id": "bad"},
        {"simulation_mode": "BAD"},
        {"measured_at": None},
    ],
)
def test_invalid_measurements_never_persist(services, ids, clock, changes):
    v = activate(services, ids)
    before = rows(services)
    with pytest.raises(InvalidData):
        services["measurements"].record(ids["metge.b"], replace(measurement(v, clock), **changes))
    assert rows(services) == before


def test_future_naive_dates_commands_and_unknown_device(services, ids, clock):
    v = activate(services, ids)
    s = services["measurements"]
    before = rows(services)
    for at in (clock.now() + timedelta(microseconds=1), clock.now().replace(tzinfo=None)):
        with pytest.raises(InvalidData):
            s.record(ids["metge.b"], replace(measurement(v, clock), measured_at=at))
    with pytest.raises(NotFound):
        s.record(ids["metge.b"], replace(measurement(v, clock), device_id=999999))
    for c in (replace(command(v), event_id="bad"), replace(command(v), mode="BAD")):
        with pytest.raises(InvalidData):
            s.simulate(ids["metge.b"], ids["patient.b"], c)
    assert rows(services) == before


def test_permissions_and_boolean_validation_at_service_boundary(services, ids, clock):
    v = activate(services, ids)
    m, s = services["monitoring"], services["measurements"]
    denied = [
        (Forbidden, lambda: m.set_consent(ids["metge.b"], ids["patient.b"], True)),
        (Forbidden, lambda: m.set_active(ids["metge.b"], ids["patient.b"], True)),
        (NotFound, lambda: m.set_consent(ids["pacient.a"], ids["patient.b"], True)),
        (NotFound, lambda: m.set_active(ids["pacient.a"], ids["patient.b"], True)),
        (Forbidden, lambda: m.set_connection(ids["pacient.b"], v["device"]["id"], True)),
        (NotFound, lambda: m.set_connection(ids["metge.a"], v["device"]["id"], True)),
        (Forbidden, lambda: s.simulate(ids["pacient.b"], ids["patient.b"], command(v))),
        (NotFound, lambda: s.simulate(ids["metge.a"], ids["patient.b"], command(v))),
        (
            NotFound,
            lambda: s.simulate(ids["metge.b"], ids["patient.b"], command(view(services, ids, "a"))),
        ),
        (NotFound, lambda: s.record(ids["metge.a"], measurement(v, clock))),
        (Forbidden, lambda: s.record(ids["pacient.b"], measurement(v, clock))),
        (InvalidData, lambda: m.set_consent(ids["pacient.b"], ids["patient.b"], 1)),
        (InvalidData, lambda: m.set_active(ids["pacient.b"], ids["patient.b"], "yes")),
        (InvalidData, lambda: m.set_connection(ids["metge.b"], v["device"]["id"], None)),
    ]
    before = rows(services)
    for error, operation in denied:
        with pytest.raises(error):
            operation()
    assert rows(services) == before


def test_notification_failure_rolls_back_after_measurement_and_alert_flush(
    services, ids, monkeypatch
):
    v = activate(services, ids)
    before = rows(services)

    def fail(*args):
        raise RuntimeError("Injected strategy failure")

    monkeypatch.setattr(services["alerts"].strategy, "prepare", fail)
    with pytest.raises(RuntimeError, match="strategy failure"):
        services["measurements"].simulate(ids["metge.b"], ids["patient.b"], command(v, "OUTSIDE"))
    assert rows(services) == before


def test_notification_insert_failure_never_reports_partial_success(services, ids):
    v = activate(services, ids)

    def fail(*args):
        raise IntegrityError("injected notification failure", {}, Exception())

    before = rows(services)
    event.listen(Notification, "before_insert", fail)
    try:
        with pytest.raises(Conflict):
            services["measurements"].simulate(
                ids["metge.b"], ids["patient.b"], command(v, "OUTSIDE")
            )
    finally:
        event.remove(Notification, "before_insert", fail)
    assert rows(services) == before


def test_review_idempotence_permissions_history_and_persistence(app, services, ids, clock):
    v = activate(services, ids)
    s = services["measurements"]
    s.record(ids["metge.b"], measurement(v, clock, 80))
    clock.value += timedelta(seconds=1)
    result = s.simulate(ids["metge.b"], ids["patient.b"], command(v, "OUTSIDE"))
    aid = result.alert_ids[0]
    before = rows(services)
    for actor, error in (("pacient.b", Forbidden), ("metge.a", NotFound)):
        with pytest.raises(error):
            services["alerts"].review(ids[actor], aid)
    with pytest.raises(NotFound):
        services["alerts"].review(ids["metge.b"], 999999)
    assert rows(services) == before
    services["alerts"].review(ids["metge.b"], aid)
    after = rows(services)
    clock.value += timedelta(hours=1)
    services["alerts"].review(ids["metge.b"], aid)
    assert rows(services) == after
    services["monitoring"].set_consent(ids["pacient.b"], ids["patient.b"], False)
    expected = view(services, ids)
    assert [m["id"] for m in expected["measurements"]] == [result.id, 1]
    other = create_app(dict(app.config), clock=clock)
    try:
        assert view(other.extensions["seniorlife"], ids) == expected
    finally:
        with other.app_context():
            db.session.remove()
            db.engine.dispose()


def test_http_patient_doctor_flow_csrf_and_notice_aggregation(client, login, services, ids, clock):
    login("pacient.b")
    html = client.get("/health").get_data(as_text=True)
    assert "Encara no hi ha mesures" in html and "Donar permís" in html
    assert "Simular" not in html and "Llindars" not in html and "Risc" not in html
    assert client.post("/health/consent", data={"state": "yes"}).status_code == 400
    assert post(client, "/health/consent", {"state": "yes"}, source="/health").status_code == 303
    assert not view(services, ids)["monitoring_active"]
    assert post(client, "/health/monitoring", {"state": "yes"}, source="/health").status_code == 303
    assert post(client, "/health/monitoring", {"state": "bad"}, source="/health").status_code == 422
    pid = ids["patient.b"]
    assert post(client, f"/medical/patients/{pid}/simulate", source="/health").status_code == 403
    v = view(services, ids)
    services["measurements"].simulate(ids["metge.b"], pid, command(v, "OUTSIDE"))
    aid = view(services, ids)["alerts"][0]["id"]
    assert post(client, f"/medical/alerts/{aid}/review", source="/health").status_code == 403
    visit = services["visits"].request(ids["pacient.b"], pid, VisitRequestData("GENERAL", "VIDEO"))
    services["visits"].schedule(
        ids["metge.b"],
        visit,
        VisitResponseData(
            clock.now() + timedelta(days=1), "Resposta amb <script>alert(1)</script>"
        ),
    )
    # Seed treatment is effective now; advance to a real scheduled occurrence.
    clock.value += timedelta(days=1)
    notices = client.get("/notices").get_data(as_text=True)
    for content in (
        "Lunèvia (fictici)",
        "Visita confirmada",
        "Pendent de revisió",
        "Mesura simulada",
    ):
        assert content in notices
    assert "<script>alert(1)</script>" not in notices and "&lt;script&gt;" in notices
    assert 'class="notice-card"' in notices and 'href="/medication"' in notices
    health = client.get("/health").get_data(as_text=True)
    assert 'class="measurement-card"' in health and "Última mesura simulada" in health
    assert "Llindars" not in health and "Risc" not in health and "Simular mesura" not in health
    assert client.get("/health/history").status_code == 200
    assert post(client, "/logout", source="/profile").status_code == 303
    login("metge.b")
    assert post(client, "/health/consent", {"state": "yes"}, source="/profile").status_code == 403
    page = f"/medical/patients/{pid}"
    assert "Controls de demostració" in client.get(page).get_data(as_text=True)
    c = command(v)
    payload = {"mode": c.mode, "event_id": c.event_id}
    assert client.post(page + "/simulate", data=payload).status_code == 400
    assert post(client, page + "/simulate", payload, source=page).status_code == 303
    assert post(client, page + "/simulate", payload, source=page).status_code == 303
    assert post(client, f"/medical/alerts/{aid}/review", source=page).status_code == 303
    assert post(client, page + "/connection", {"state": "no"}, source=page).status_code == 303
    assert post(client, page + "/connection", {"state": "yes"}, source=page).status_code == 303
    assert not view(services, ids)["monitoring_active"]
    assert post(client, page + "/simulate", payload, source=page).status_code == 409
    assert post(client, "/logout", source="/profile").status_code == 303
    login("metge.a")
    assert client.get(page).status_code == 404
    assert post(client, page + "/connection", {"state": "no"}, source="/profile").status_code == 404
    assert post(client, page + "/simulate", payload, source="/profile").status_code == 404
    assert post(client, f"/medical/alerts/{aid}/review", source="/profile").status_code == 404
    assert "Pere Vidal" not in client.get("/notices").get_data(as_text=True)
    assert post(client, "/logout", source="/profile").status_code == 303
    login("pacient.a")
    assert "Lunèvia (fictici)" not in client.get("/notices").get_data(as_text=True)
    assert "Encara no hi ha mesures" in client.get("/health").get_data(as_text=True)


def test_reads_do_not_write_and_intake_changes_notice_reminders(
    client, login, services, ids, clock
):
    clock.value += timedelta(days=1)
    login("pacient.b")
    before = rows(services)
    for path in ("/health", "/health/history", "/notices", "/"):
        assert client.get(path).status_code == 200
    assert rows(services) == before
    day = services["medication"].daily_view(ids["pacient.b"], ids["patient.b"])
    due = next(m for m in day["items"] if m["due"])
    before_html = client.get("/notices").get_data(as_text=True)
    services["medication"].set_intake(
        ids["pacient.b"], due["prescription_id"], due["day"], due["minute"], True
    )
    after_html = client.get("/notices").get_data(as_text=True)
    assert before_html.count('class="notice-card"') == after_html.count('class="notice-card"') + 1


def test_incremental_phase4_upgrade_preserves_every_previous_row(tmp_path, clock):
    app = create_app(
        {
            "TESTING": True,
            "SECRET_KEY": "migration-test",
            "SQLALCHEMY_DATABASE_URI": "sqlite:///" + (tmp_path / "upgrade.sqlite").as_posix(),
        },
        clock=clock,
    )
    with app.app_context():
        try:
            upgrade(revision="91c4e6b28a30")
            with db.engine.begin() as connection:
                seed_phase2(connection)
                connection.execute(
                    text(
                        "INSERT INTO medication_intake (prescription_id,revision_id,"
                        "scheduled_date,scheduled_minute,scheduled_at,status,taken_at) "
                        "VALUES (1,1,'2026-12-01',480,100,'TAKEN',200)"
                    )
                )
                tables = set(inspect(connection).get_table_names()) - {"alembic_version"}
                columns = snapshot_columns(connection, tables)
                before = snapshot_rows(connection, columns)
            upgrade()
            upgrade()
            check()
            with db.engine.connect() as connection:
                assert snapshot_rows(connection, columns) == before
                assert connection.execute(text("PRAGMA foreign_key_check")).all() == []
                assert connection.scalar(text("SELECT count(*) FROM iot_device")) == 1
                for t in ("consent_event", "measurement", "alert", "notification"):
                    assert connection.scalar(text(f"SELECT count(*) FROM {t}")) == 0
        finally:
            db.session.remove()
            db.engine.dispose()


def test_consent_event_failure_rolls_back_both_state_and_history(services, ids):
    def fail(*args):
        raise RuntimeError("Injected consent write failure")

    before = rows(services)
    event.listen(ConsentEvent, "before_insert", fail)
    try:
        with pytest.raises(RuntimeError, match="consent write failure"):
            services["monitoring"].set_consent(ids["pacient.b"], ids["patient.b"], True)
    finally:
        event.remove(ConsentEvent, "before_insert", fail)
    assert rows(services) == before


def test_new_database_constraints_reject_inconsistent_and_duplicate_rows(services, ids):
    v = activate(services, ids)
    services["measurements"].simulate(ids["metge.b"], ids["patient.b"], command(v, "OUTSIDE"))
    commands = [
        "UPDATE iot_device SET connection_status='BROKEN'",
        "UPDATE iot_device SET patient_id=999999",
        "UPDATE consent_event SET action='UNKNOWN'",
        "UPDATE measurement SET unit='wrong'",
        "UPDATE measurement SET measured_at=received_at+1",
        "UPDATE measurement SET simulation_mode='BAD'",
        "UPDATE alert SET status='REVIEWED'",
        "UPDATE alert SET minimum_snapshot=maximum_snapshot",
        "UPDATE alert SET kind='EMERGENCY'",
        "UPDATE notification SET channel='EMAIL'",
        "UPDATE notification SET is_simulated=0",
        "INSERT INTO measurement (event_id,device_id,vital_sign_id,simulation_mode,value,unit,"
        "measured_at,received_at) SELECT event_id,device_id,vital_sign_id,simulation_mode,"
        "value,unit,measured_at,received_at FROM measurement",
        "INSERT INTO alert (measurement_id,kind,risk,status,value_snapshot,unit_snapshot,"
        "minimum_snapshot,maximum_snapshot,message,created_at,doctor_recipient_id) "
        "SELECT measurement_id,kind,risk,status,value_snapshot,unit_snapshot,minimum_snapshot,"
        "maximum_snapshot,message,created_at,doctor_recipient_id FROM alert",
        "INSERT INTO notification "
        "(alert_id,channel,recipient_label,message,created_at,is_simulated) "
        "SELECT alert_id,channel,recipient_label,message,created_at,is_simulated FROM notification",
    ]
    before = rows(services)
    for sql in commands:
        with pytest.raises(IntegrityError):
            with services["sessions"].begin() as session:
                session.execute(text(sql))
    assert rows(services) == before


def test_post_approval_corrections_preserve_monitoring_and_alert_history(services, ids):
    from src.app.interfaces.medical import RecordData, ReviewData

    v = activate(services, ids)
    services["measurements"].simulate(ids["metge.b"], ids["patient.b"], command(v, "OUTSIDE"))
    before = rows(services)
    r = v["record"]
    data = RecordData(**{name: r[name] for name in RecordData.__dataclass_fields__})
    services["records"].review(
        ids["metge.b"],
        ids["patient.b"],
        ReviewData(replace(data, notes="Correcció posterior"), True, True, False),
    )
    assert rows(services) == before
    assert view(services, ids)["record"]["status"] == "VALIDATED"


def test_full_initial_record_to_monitoring_alert_review_and_intake(services, ids, clock):
    """One patient completes M1–M5, without relying on the validated B fixture."""
    v = ready(services, ids, clock, prescription=True)
    patient, owner, doctor = ids["patient.a"], ids["pacient.a"], ids["metge.a"]
    services["monitoring"].set_consent(owner, patient, True)
    with pytest.raises(PreconditionFailed):
        services["monitoring"].set_active(owner, patient, True)
    services["records"].validate(doctor, patient)
    assert not view(services, ids, "a")["monitoring_active"]
    services["monitoring"].set_active(owner, patient, True)
    normal = services["measurements"].simulate(doctor, patient, command(v))
    outside = services["measurements"].simulate(doctor, patient, command(v, "OUTSIDE"))
    assert not normal.alert_ids and len(outside.alert_ids) == 1
    dashboard = services["queries"].dashboard(doctor)
    assert dashboard["pending"] == 0 and dashboard["alerts"][0]["id"] == outside.alert_ids[0]
    assert services["queries"].dashboard(ids["metge.b"])["alerts"] == []
    services["alerts"].review(doctor, outside.alert_ids[0])
    clock.value += timedelta(days=1)
    day = services["medication"].daily_view(owner, patient)
    dose = next(m for m in day["items"] if m["due"])
    services["medication"].set_intake(
        owner, dose["prescription_id"], dose["day"], dose["minute"], True
    )
    assert services["medication"].daily_view(owner, patient)["taken"] == 1
    services["monitoring"].set_consent(owner, patient, False)
    v = view(services, ids, "a")
    assert len(v["measurements"]) == 2 and v["alerts"][0]["status"] == "REVIEWED"
    assert not v["monitoring_active"]
