"""CA-M3-01–04: real persistence, boundaries, revisions, roles and CSRF."""

from dataclasses import replace
from datetime import UTC, date, datetime, timedelta

import pytest
from flask_migrate import check, upgrade
from sqlalchemy import event, func, inspect, select, text
from sqlalchemy.exc import IntegrityError

from src.app import create_app
from src.app.extensions import db
from src.app.interfaces.medical import PrescriptionData, ReviewData
from src.app.models import MedicationIntake, Prescription, PrescriptionRevision
from src.app.services.errors import (
    Forbidden,
    InvalidData,
    InvalidTransition,
    NotFound,
    PreconditionFailed,
)
from tests.integration.test_medical_workflow import data, pending, post, ready


@pytest.fixture
def treatment(services, ids, clock):
    # Yesterday's approval means morning doses today are real, never retroactive.
    clock.value -= timedelta(days=1)
    ready(services, ids, clock)
    services["records"].validate(ids["metge.a"], ids["patient.a"])
    prescription = services["medication"].create(
        ids["metge.a"],
        ids["patient.a"],
        PrescriptionData("Demo matí i vespre", 1, "unitat fictícia", (480, 1200)),
    )
    clock.value += timedelta(days=1)
    return prescription


def daily(services, ids):
    return services["medication"].daily_view(ids["pacient.a"], ids["patient.a"])


def intake_rows(services):
    with services["sessions"]() as session:
        return [
            (i.prescription_id, i.revision_id, i.status, i.taken_at)
            for i in session.scalars(select(MedicationIntake))
        ]


def test_daily_next_day_and_reads_never_write(services, ids, clock, treatment):
    view = daily(services, ids)
    assert [(i["hour"], i["due"], i["status"]) for i in view["items"]] == [
        ("08:00", True, "NOT_RECORDED"),
        ("20:00", False, "NOT_RECORDED"),
    ]
    assert view["taken"] == 0 and view["total"] == 2 and view["pending"] == 1
    assert [(i["day"], i["hour"]) for i in view["upcoming"]] == [
        (date(2026, 12, 4), "20:00"),
        (date(2026, 12, 5), "08:00"),
    ]
    assert daily(services, ids) == view
    assert intake_rows(services) == []
    clock.value = datetime(2026, 12, 4, 23, 1, tzinfo=UTC)  # Madrid already tomorrow.
    assert daily(services, ids)["today"] == date(2026, 12, 5)
    assert all(not i["due"] for i in daily(services, ids)["items"])


def test_mark_unmark_idempotent_and_persistent_in_new_app(app, services, ids, clock, treatment):
    service = services["medication"]
    day = daily(services, ids)["today"]
    service.set_intake(ids["pacient.a"], treatment, day, 480, True)
    before = intake_rows(services)
    clock.value += timedelta(minutes=5)
    service.set_intake(ids["pacient.a"], treatment, day, 480, True)
    assert intake_rows(services) == before
    assert daily(services, ids)["taken"] == 1
    other = create_app(dict(app.config), clock=clock)
    try:
        assert (
            other.extensions["seniorlife"]["medication"].daily_view(
                ids["pacient.a"], ids["patient.a"]
            )["taken"]
            == 1
        )
    finally:
        with other.app_context():
            db.engine.dispose()
    service.set_intake(ids["pacient.a"], treatment, day, 480, False)
    service.set_intake(ids["pacient.a"], treatment, day, 480, False)
    rows = intake_rows(services)
    assert len(rows) == 1 and rows[0][2:] == ("NOT_RECORDED", None)
    assert daily(services, ids)["taken"] == 0


@pytest.mark.parametrize("taken", [True, False])
def test_intake_permissions_dates_and_tampering(services, ids, clock, treatment, taken):
    s = services["medication"]
    day = daily(services, ids)["today"]
    for actor, error in [("metge.a", Forbidden), ("metge.b", Forbidden), ("pacient.b", NotFound)]:
        with pytest.raises(error):
            s.set_intake(ids[actor], treatment, day, 480, taken)
    for invalid_day in [day - timedelta(days=1), day + timedelta(days=1)]:
        with pytest.raises(PreconditionFailed):
            s.set_intake(ids["pacient.a"], treatment, invalid_day, 480, taken)
    with pytest.raises(PreconditionFailed):
        s.set_intake(ids["pacient.a"], treatment, day, 1200, taken)
    with pytest.raises(NotFound):
        s.set_intake(ids["pacient.a"], treatment, day, 481, taken)
    for minute, value in [(-1, taken), (1440, taken), (True, taken), (480, "yes")]:
        with pytest.raises(InvalidData):
            s.set_intake(ids["pacient.a"], treatment, day, minute, value)
    assert intake_rows(services) == []


@pytest.mark.parametrize("mark_first", [False, True])
def test_midday_change_withdrawal_preserves_untouched_and_taken_history(
    services, ids, clock, treatment, mark_first
):
    s, actor = services["medication"], ids["pacient.a"]
    original = daily(services, ids)["items"][0].copy()
    if mark_first:
        s.set_intake(actor, treatment, original["day"], 480, True)
        original = daily(services, ids)["items"][0].copy()
    s.update(ids["metge.a"], treatment, PrescriptionData("Nova pauta", 2, "u noves", (480, 1260)))
    items = daily(services, ids)["items"]
    assert items[0] == original
    assert [(i["hour"], i["name"], i["dose"]) for i in items] == [
        ("08:00", "Demo matí i vespre", 1),
        ("21:00", "Nova pauta", 2),
    ]
    # Same normalized data, no additional revision.
    s.update(ids["metge.a"], treatment, PrescriptionData(" Nova pauta ", 2, "u noves", (1260, 480)))
    with services["sessions"]() as session:
        assert (
            session.scalar(
                select(func.count())
                .select_from(PrescriptionRevision)
                .where(PrescriptionRevision.prescription_id == treatment)
            )
            == 2
        )
    clock.value = datetime(2026, 12, 4, 20, 0, tzinfo=UTC)  # Exactly 21:00 Madrid.
    s.withdraw(ids["metge.a"], treatment)
    assert len(daily(services, ids)["items"]) == 2
    assert daily(services, ids)["upcoming"] == []
    # Even a withdrawn treatment's elapsed intake can still be recorded today.
    s.set_intake(actor, treatment, original["day"], 1260, True)
    clock.value += timedelta(minutes=1)
    s.withdraw(ids["metge.a"], treatment)
    with services["sessions"]() as session:
        assert session.get(Prescription, treatment).withdrawn_at == datetime(
            2026, 12, 4, 20, 0, tzinfo=UTC
        )
    with pytest.raises(InvalidTransition):
        s.update(ids["metge.a"], treatment, PrescriptionData("No reactivar", 1, "u", (480,)))
    prior = daily(services, ids)["items"]
    clock.value += timedelta(days=1)
    assert daily(services, ids)["items"] == []
    history = s.occurrences(
        actor,
        ids["patient.a"],
        datetime(2026, 12, 3, 23, tzinfo=UTC),
        datetime(2026, 12, 4, 23, tzinfo=UTC),
    )
    assert [(i["name"], i["dose"], i["status"]) for i in history] == [
        (i["name"], i["dose"], i["status"]) for i in prior
    ]


def test_creation_and_update_exactly_at_dose_no_retroactive_or_duplicate(
    services, ids, clock, treatment
):
    s = services["medication"]
    clock.value = datetime(2026, 12, 4, 7, tzinfo=UTC)  # Exactly 08:00 Madrid.
    s.update(ids["metge.a"], treatment, PrescriptionData("A partir d'ara", 3, "u", (480, 1200)))
    # A second revision at the same instant is an empty interval, not a duplicate.
    s.update(ids["metge.a"], treatment, PrescriptionData("Última pauta", 4, "u", (480, 1260)))
    today = daily(services, ids)
    assert [(i["hour"], i["dose"]) for i in today["items"]] == [("08:00", 1), ("21:00", 4)]
    new = s.create(
        ids["metge.a"], ids["patient.a"], PrescriptionData("Nou avui", 1, "u", (480, 1200))
    )
    assert [(i["hour"]) for i in daily(services, ids)["items"] if i["prescription_id"] == new] == [
        "20:00"
    ]
    s.set_intake(ids["pacient.a"], treatment, today["today"], 480, True)
    assert len(intake_rows(services)) == 1


def test_active_management_assignment_and_rollback(services, ids, clock, treatment):
    s = services["medication"]
    before = daily(services, ids)
    for actor, error in [("pacient.a", Forbidden), ("pacient.b", Forbidden), ("metge.b", NotFound)]:
        for command in [
            lambda: s.update(ids[actor], treatment, PrescriptionData("Intrús", 2, "u", (480,))),
            lambda: s.withdraw(ids[actor], treatment),
        ]:
            with pytest.raises(error):
                command()

    def fail(session, context):
        raise RuntimeError("Injected after SQL flush")

    event.listen(services["sessions"], "after_flush", fail)
    try:
        with pytest.raises(RuntimeError):
            s.update(ids["metge.a"], treatment, PrescriptionData("Error", 2, "u", (1260,)))
        with pytest.raises(RuntimeError):
            s.set_intake(ids["pacient.a"], treatment, before["today"], 480, True)
    finally:
        event.remove(services["sessions"], "after_flush", fail)
    assert daily(services, ids) == before and intake_rows(services) == []


def test_medical_corrections_after_approval_leave_intakes_and_revisions(
    services, ids, clock, treatment
):
    s = services["medication"]
    s.set_intake(ids["pacient.a"], treatment, daily(services, ids)["today"], 480, True)
    before = daily(services, ids)
    services["records"].review(
        ids["metge.a"],
        ids["patient.a"],
        ReviewData(
            replace(
                data(clock),
                planned_visit_at=data(clock).planned_visit_at - timedelta(days=1),
                notes="Correcció després d'aprovar",
            ),
            True,
            True,
            False,
        ),
    )
    assert daily(services, ids) == before


def test_proposals_never_produce_intakes(services, ids, clock):
    pending(services, ids, clock)
    services["medication"].create(
        ids["metge.a"], ids["patient.a"], PrescriptionData("Proposta", 1, "u", (480, 1200))
    )
    assert daily(services, ids)["items"] == [] and daily(services, ids)["upcoming"] == []


@pytest.mark.parametrize(
    "change",
    [
        {"dose": 0},
        {"dose": float("nan")},
        {"dose": float("inf")},
        {"dose_unit": " "},
        {"name": ""},
        {"minutes": (480, 480)},
        {"minutes": (1440,)},
    ],
)
def test_invalid_active_updates_preserve_the_entire_plan(services, ids, treatment, change):
    before = daily(services, ids)
    with pytest.raises(InvalidData):
        services["medication"].update(
            ids["metge.a"],
            treatment,
            replace(PrescriptionData("Canvi", 2, "u", (480, 1200)), **change),
        )
    assert daily(services, ids) == before
    assert (
        len(services["queries"].patient_view(ids["metge.a"], ids["patient.a"])["treatment_history"])
        == 1
    )


@pytest.mark.parametrize(
    "instant,expected",
    [
        (datetime(2027, 3, 28, 0, tzinfo=UTC), ["03:30"]),
        (datetime(2027, 10, 31, 0, tzinfo=UTC), ["02:30", "03:30"]),
    ],
)
def test_medication_dst_skips_missing_hour_and_uses_first_ambiguous_hour(
    services, ids, clock, treatment, instant, expected
):
    clock.value = instant - timedelta(days=1)
    services["medication"].update(
        ids["metge.a"], treatment, PrescriptionData("Canvi d'hora", 1, "u", (150, 210))
    )
    clock.value = instant
    view = daily(services, ids)
    assert [i["hour"] for i in view["items"]] == expected
    if len(expected) == 2:
        assert view["items"][0]["at"] == datetime(2027, 10, 31, 0, 30, tzinfo=UTC)
    assert len({(i["day"], i["minute"]) for i in view["items"]}) == len(expected)


def test_upcoming_24h_endpoint_is_inclusive_and_now_is_excluded(services, ids, clock, treatment):
    clock.value = datetime(2026, 12, 4, 7, tzinfo=UTC)
    view = daily(services, ids)
    assert [(i["day"], i["hour"]) for i in view["upcoming"]] == [
        (date(2026, 12, 4), "20:00"),
        (date(2026, 12, 5), "08:00"),
    ]
    assert view["upcoming"][-1]["at"] == clock.now() + timedelta(hours=24)


def test_patient_http_checklist_csrf_home_reminders_and_secondary_record(
    client, login, services, ids, clock, treatment
):
    login()
    html = client.get("/medication").get_data(as_text=True)
    assert "0 de 2 preses fetes" in html and "Ja l&#39;he pres" in html
    assert "Més tard" in html and "20:00" in html and "Demà" in html
    path = f"/medication/{treatment}/intakes"
    values = {"day": "2026-12-04", "minute": "480", "taken": "yes"}
    assert client.post(path, data=values).status_code == 400
    assert post(client, path, values, source="/medication").status_code == 303
    html = client.get("/medication").get_data(as_text=True)
    assert "1 de 2 preses fetes" in html and "Desfer marca" in html and "Presa registrada" in html
    assert post(client, path, values, source="/medication").status_code == 303
    assert len(intake_rows(services)) == 1
    assert post(client, path, {**values, "minute": "1200"}, source="/medication").status_code == 409
    assert (
        post(client, path, {**values, "taken": "toggle"}, source="/medication").status_code == 422
    )
    assert post(client, path, {**values, "minute": "nan"}, source="/medication").status_code == 422
    assert (
        post(client, path, {**values, "day": "bad-date"}, source="/medication").status_code == 422
    )
    assert post(client, path, {**values, "taken": "no"}, source="/medication").status_code == 303
    home = client.get("/").get_data(as_text=True)
    assert "El teu dia" in home and "Demo matí i vespre" in home and "Pròxima presa" in home
    assert "1 presa pendent" in home
    health = client.get("/health").get_data(as_text=True)
    assert "<details ><summary>El meu registre mèdic" in health
    assert "Configuració cardíaca" not in health and "LOW" not in health
    # P10 review: the profile now opens the record directly, without passing through Salut.
    assert 'href="/medical-record"' in client.get("/profile").get_data(as_text=True)
    record = client.get("/medical-record").get_data(as_text=True)
    assert "Tractament aprovat" in record and "Demo matí i vespre" in record


def test_medication_http_cross_access_and_doctor_edit_retry(
    client, login, services, ids, clock, treatment
):
    login("pacient.b")
    path = f"/medication/{treatment}/intakes"
    values = {"day": "2026-12-04", "minute": "480", "taken": "yes"}
    assert post(client, path, values, source="/profile").status_code == 404
    assert post(client, "/medication/999999/intakes", values, source="/profile").status_code == 404
    post(client, "/logout", source="/profile")
    login("metge.a")
    base = f"/medical/patients/{ids['patient.a']}"
    edit = base + f"/prescriptions/{treatment}/edit"
    values = {"name": "Editat", "dose": "2", "dose_unit": "u", "hours": "08:00, 21:00"}
    assert client.post(edit, data=values).status_code == 400
    assert post(client, edit, values, source=base).status_code == 303
    bad = post(client, edit, {**values, "hours": "08:00, 08:00"}, source=base)
    assert bad.status_code == 422 and 'value="Editat"' in bad.get_data(as_text=True)
    assert "Historial de revisions" in client.get(base).get_data(as_text=True)
    assert client.get("/medication").status_code == 403
    assert (
        post(
            client, path, {"day": "2026-12-04", "minute": "480", "taken": "yes"}, source=base
        ).status_code
        == 403
    )
    wrong_route = f"/medical/patients/{ids['patient.b']}/prescriptions/{treatment}/withdraw"
    assert post(client, wrong_route, source=base).status_code == 404
    withdraw = base + f"/prescriptions/{treatment}/withdraw"
    assert client.post(withdraw).status_code == 400
    assert post(client, withdraw, source=base).status_code == 303
    assert post(client, withdraw, source=base).status_code == 303
    assert post(client, edit, values, source=base).status_code == 409
    post(client, "/logout", source="/profile")
    login("metge.b")
    assert post(client, edit, values, source="/profile").status_code == 404
    assert post(client, withdraw, source="/profile").status_code == 404
    assert intake_rows(services) == []


def test_intake_database_constraints(services, ids, clock, treatment):
    services["medication"].set_intake(
        ids["pacient.a"], treatment, daily(services, ids)["today"], 480, True
    )
    rows = intake_rows(services)
    revision = rows[0][1]
    other = services["medication"].create(
        ids["metge.a"], ids["patient.a"], PrescriptionData("Altre", 1, "u", (480,))
    )
    invalid = [
        "INSERT INTO medication_intake "
        "(prescription_id,revision_id,scheduled_date,scheduled_minute,scheduled_at,status) "
        f"VALUES ({treatment},{revision},'2026-12-04',480,1,'NOT_RECORDED')",
        f"UPDATE medication_intake SET prescription_id={other}",
        "UPDATE medication_intake SET scheduled_minute=481",
        "UPDATE medication_intake SET status='UNKNOWN'",
        "UPDATE medication_intake SET taken_at=NULL",
        "UPDATE medication_intake SET taken_at=scheduled_at-1",
        "UPDATE medication_intake SET status='NOT_RECORDED'",
        f"DELETE FROM prescription_revision WHERE id={revision}",
    ]
    for sql in invalid:
        with pytest.raises(IntegrityError):
            with services["sessions"].begin() as session:
                session.execute(text(sql))
    assert intake_rows(services) == rows
    with services["sessions"]() as session:
        assert session.execute(text("PRAGMA foreign_key_check")).all() == []


def test_phase3_upgrade_preserves_entire_phase2_database(tmp_path, clock):
    app = create_app(
        {
            "TESTING": True,
            "SECRET_KEY": "migration-medication",
            "SQLALCHEMY_DATABASE_URI": "sqlite:///" + (tmp_path / "phase2.sqlite").as_posix(),
        },
        clock=clock,
    )
    from tests.historical_data import seed_phase2, snapshot_columns, snapshot_rows

    with app.app_context():
        upgrade(revision="d77ba74eb6a0")
        # Use the historical schema, not ORM fields added by later extensions.
        with db.engine.begin() as connection:
            seed_phase2(connection)
        with db.engine.connect() as connection:
            tables = set(inspect(connection).get_table_names()) - {"alembic_version"}
            columns = snapshot_columns(connection, tables)
            before = snapshot_rows(connection, columns)
        upgrade()
        upgrade()
        check()
        with db.engine.connect() as connection:
            assert snapshot_rows(connection, columns) == before
            assert connection.scalar(text("SELECT count(*) FROM medication_intake")) == 0
            assert connection.execute(text("PRAGMA foreign_key_check")).all() == []
        db.session.remove()
        db.engine.dispose()
