"""Authorized extension: requests, scheduling, isolation and incremental migration."""

from datetime import UTC, datetime, timedelta
from html.parser import HTMLParser

import pytest
from flask_migrate import check, downgrade, upgrade
from sqlalchemy import event, inspect, text
from sqlalchemy.exc import IntegrityError

from src.app import create_app
from src.app.extensions import db
from src.app.interfaces.visits import VISIT_REASONS, VisitRequestData, VisitResponseData
from src.app.models import MedicalVisit
from src.app.services.errors import (
    Forbidden,
    InvalidData,
    InvalidTransition,
    NotFound,
    PreconditionFailed,
)
from tests.historical_data import seed_phase2, snapshot_columns, snapshot_rows
from tests.integration.test_medical_workflow import post, ready


def untouched(services):
    with services["sessions"]() as session:
        tables = [t for t in db.metadata.tables if t != "medical_visit"]
        return {t: session.execute(text(f'SELECT * FROM "{t}" ORDER BY id')).all() for t in tables}


@pytest.mark.parametrize("reason", list(VISIT_REASONS))
@pytest.mark.parametrize("modality", ["VIDEO", "IN_PERSON"])
def test_all_reasons_and_modalities_persist_without_side_effects(
    services, ids, clock, reason, modality
):
    before = untouched(services)
    visit_id = services["visits"].request(
        ids["pacient.a"], ids["patient.a"], VisitRequestData(reason, modality, "  Nota personal  ")
    )
    with services["sessions"]() as session:
        visit = session.get(MedicalVisit, visit_id)
        assert visit.status == "REQUESTED" and visit.scheduled_at is None
        assert visit.doctor_id == ids["metge.a"] and visit.purpose == "FOLLOW_UP"
        assert (visit.reason, visit.modality, visit.request_note) == (
            reason,
            modality,
            "Nota personal",
        )
        assert visit.requested_at == clock.now()
    assert untouched(services) == before


@pytest.mark.parametrize("state", ["DRAFT", "PENDING_REVIEW", "PENDING_TESTS", "VALIDATED"])
def test_scheduling_preserves_every_record_state_and_initial_visits(services, ids, clock, state):
    if state != "DRAFT":
        ready(services, ids, clock)
        if state == "PENDING_TESTS":
            services["records"].request_tests(ids["metge.a"], ids["patient.a"], "Proves fictícies")
        elif state == "VALIDATED":
            services["records"].validate(ids["metge.a"], ids["patient.a"])
    before = untouched(services)
    initial = services["queries"].patient_view(ids["pacient.a"], ids["patient.a"])["visits"]
    visit_id = services["visits"].request(
        ids["pacient.a"], ids["patient.a"], VisitRequestData("GENERAL", "VIDEO")
    )
    response = VisitResponseData(clock.now() + timedelta(days=2), "Ens veurem aviat.")
    services["visits"].schedule(ids["metge.a"], visit_id, response)
    clock.value += timedelta(minutes=5)
    services["visits"].schedule(ids["metge.a"], visit_id, response)
    view = services["queries"].patient_view(ids["pacient.a"], ids["patient.a"])
    assert view["record"]["status"] == state and view["visits"] == initial
    assert len(view["visit_requests"]) == 1
    assert (view["visit_requests"][0]["at"], view["visit_requests"][0]["response"]) == (
        response.scheduled_at,
        response.response_note,
    )
    assert services["queries"].dashboard(ids["metge.a"])["visit_requests"] == []
    assert untouched(services) == before
    with pytest.raises(InvalidTransition):
        services["visits"].schedule(
            ids["metge.a"], visit_id, VisitResponseData(clock.now() + timedelta(days=3))
        )


def test_follow_up_never_replaces_initial_validation_prerequisite(services, ids, clock):
    view = ready(services, ids, clock)
    initial_id = view["visits"][0]["id"]
    with services["sessions"].begin() as session:
        initial = session.get(MedicalVisit, initial_id)
        initial.status, initial.completed_at = "SCHEDULED", None
    visit_id = services["visits"].request(
        ids["pacient.a"], ids["patient.a"], VisitRequestData("MEDICATION", "IN_PERSON")
    )
    services["visits"].schedule(
        ids["metge.a"], visit_id, VisitResponseData(clock.now() + timedelta(days=1))
    )
    # Both visits can coexist; follow-up cannot bypass the initial workflow.
    with pytest.raises(PreconditionFailed):
        services["records"].validate(ids["metge.a"], ids["patient.a"])
    with pytest.raises(InvalidTransition):
        services["records"].complete_visit(ids["metge.a"], visit_id)
    services["records"].complete_visit(ids["metge.a"], initial_id)
    services["records"].validate(ids["metge.a"], ids["patient.a"])
    assert (
        services["queries"].patient_view(ids["pacient.a"], ids["patient.a"])["record"]["status"]
        == "VALIDATED"
    )


def test_service_permissions_and_invalid_input_change_nothing(services, ids, clock):
    service = services["visits"]
    for actor, error in [("pacient.b", NotFound), ("metge.a", Forbidden), ("metge.b", Forbidden)]:
        with pytest.raises(error):
            service.request(ids[actor], ids["patient.a"], VisitRequestData("GENERAL", "VIDEO"))
    for request in [
        VisitRequestData("bad", "VIDEO"),
        VisitRequestData("GENERAL", "bad"),
        VisitRequestData("OTHER", "VIDEO", "x" * 2001),
    ]:
        with pytest.raises(InvalidData):
            service.request(ids["pacient.a"], ids["patient.a"], request)
    visit_id = service.request(
        ids["pacient.a"], ids["patient.a"], VisitRequestData("OTHER", "VIDEO")
    )
    before = untouched(services)
    for actor, error in [("pacient.a", Forbidden), ("pacient.b", Forbidden), ("metge.b", NotFound)]:
        with pytest.raises(error):
            service.get_request(ids[actor], visit_id)
        with pytest.raises(error):
            service.schedule(
                ids[actor], visit_id, VisitResponseData(clock.now() + timedelta(days=1))
            )
    for at in [None, datetime(2027, 1, 1), clock.now(), clock.now() - timedelta(days=1)]:
        with pytest.raises(InvalidData):
            service.schedule(ids["metge.a"], visit_id, VisitResponseData(at))
    with pytest.raises(InvalidData):
        service.schedule(
            ids["metge.a"], visit_id, VisitResponseData(clock.now() + timedelta(days=1), "x" * 2001)
        )
    assert service.get_request(ids["metge.a"], visit_id)["status"] == "REQUESTED"
    assert untouched(services) == before


def test_request_and_response_rollback_after_flush(services, ids, clock):
    def fail(session, context):
        raise RuntimeError("Injected flush failure")

    event.listen(services["sessions"], "after_flush", fail)
    try:
        with pytest.raises(RuntimeError):
            services["visits"].request(
                ids["pacient.a"], ids["patient.a"], VisitRequestData("GENERAL", "VIDEO")
            )
    finally:
        event.remove(services["sessions"], "after_flush", fail)
    assert services["queries"].dashboard(ids["metge.a"])["visit_requests"] == []
    visit_id = services["visits"].request(
        ids["pacient.a"], ids["patient.a"], VisitRequestData("GENERAL", "VIDEO")
    )
    event.listen(services["sessions"], "after_flush", fail)
    try:
        with pytest.raises(RuntimeError):
            services["visits"].schedule(
                ids["metge.a"], visit_id, VisitResponseData(clock.now() + timedelta(days=1))
            )
    finally:
        event.remove(services["sessions"], "after_flush", fail)
    assert services["visits"].get_request(ids["metge.a"], visit_id)["status"] == "REQUESTED"


def test_http_request_response_persistence_csrf_and_foreign_access(
    app, client, login, services, ids, clock
):
    path = "/health/visit-request"
    assert client.get(path).status_code == 302
    login()
    html = client.get(path).get_data(as_text=True)
    assert html.count('type="radio"') == 6 and html.count('name="reason"') == 4
    for title in [
        "Revisió general",
        "Dubtes sobre la medicació",
        "No em trobo bé",
        "Altres consultes",
        "Videotrucada",
        "Presencial",
    ]:
        assert title in html
    assert "no és per a urgències" in html
    assert client.post(path, data={"reason": "GENERAL", "modality": "VIDEO"}).status_code == 400
    assert post(client, path, {}).status_code == 422
    assert post(client, path, {"reason": "invalid", "modality": "VIDEO"}).status_code == 422
    assert post(client, path, {"reason": "GENERAL", "modality": "invalid"}).status_code == 422
    assert (
        post(
            client, path, {"reason": "GENERAL", "modality": "VIDEO", "note": "x" * 2001}
        ).status_code
        == 422
    )
    assert (
        post(
            client,
            path,
            {
                "reason": "MEDICATION",
                "modality": "IN_PERSON",
                "note": "<script>nota</script>",
                "patient_id": ids["patient.b"],
                "doctor_id": ids["metge.b"],
            },
        ).status_code
        == 303
    )
    health = client.get("/health").get_data(as_text=True)
    assert (
        "Hem enviat la teva sol·licitud" in health and "&lt;script&gt;nota&lt;/script&gt;" in health
    )
    visit_id = services["queries"].dashboard(ids["metge.a"])["visit_requests"][0]["id"]
    assert services["queries"].dashboard(ids["metge.b"])["visit_requests"] == []
    schedule = f"/medical/visit-requests/{visit_id}/schedule"
    assert client.get(schedule).status_code == 403
    assert post(client, schedule, {}, source="/profile").status_code == 403
    post(client, "/logout", source="/profile")
    login("pacient.b")
    assert "&lt;script&gt;nota&lt;/script&gt;" not in client.get("/health").get_data(as_text=True)
    assert client.get(schedule).status_code == 403
    post(client, "/logout", source="/profile")
    login("metge.b")
    assert client.get(path).status_code == 403
    assert (
        post(
            client, path, {"reason": "GENERAL", "modality": "VIDEO"}, source="/profile"
        ).status_code
        == 403
    )
    assert (
        client.get(schedule).status_code
        == client.get("/medical/visit-requests/999999/schedule").status_code
        == 404
    )
    assert (
        post(client, schedule, {"scheduled_at": "2026-12-06T10:00"}, source="/profile").status_code
        == 404
    )
    post(client, "/logout", source="/profile")
    login("metge.a")
    assert "Dubtes sobre la medicació" in client.get("/").get_data(as_text=True)
    assert "&lt;script&gt;nota&lt;/script&gt;" in client.get(schedule).get_data(as_text=True)
    assert client.post(schedule, data={"scheduled_at": "2026-12-06T10:00"}).status_code == 400
    for at in ["bad-date", "2026-12-03T10:00", "2027-03-28T02:30"]:
        assert post(client, schedule, {"scheduled_at": at}).status_code == 422
    assert (
        post(
            client,
            schedule,
            {"scheduled_at": "2026-12-06T10:00", "response_note": "Ens veiem diumenge."},
        ).status_code
        == 303
    )
    assert "Sol·licituds de visita pendents" in client.get("/").get_data(as_text=True)
    assert services["queries"].dashboard(ids["metge.a"])["visit_requests"] == []
    other = create_app(dict(app.config), clock=clock)
    try:
        view = other.extensions["seniorlife"]["queries"].patient_view(
            ids["pacient.a"], ids["patient.a"]
        )
        assert view["visit_requests"][0]["response"] == "Ens veiem diumenge."
        assert view["visit_requests"][0]["at"] == datetime(2026, 12, 6, 9, tzinfo=UTC)
    finally:
        with other.app_context():
            db.engine.dispose()
    post(client, "/logout", source="/profile")
    login()
    health = client.get("/health").get_data(as_text=True)
    assert (
        "Ens veiem diumenge." in health and "06/12/2026" in health and "Visita confirmada" in health
    )


class CardParser(HTMLParser):
    def __init__(self):
        super().__init__()
        self.cards, self.depth, self.card = [], 0, None

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if "module-card" in attrs.get("class", "").split():
            self.card = dict(tag=tag, attrs=attrs, children=[], text="")
            self.cards.append(self.card)
            self.depth = 1
        elif self.card:
            self.card["children"].append(tag)
            if tag not in {"i", "br", "input"}:
                self.depth += 1
            elif tag == "i":
                self.depth += 1  # Icons have an explicit closing tag.

    def handle_endtag(self, tag):
        if self.card:
            self.depth -= 1
            if self.depth == 0:
                self.card = None

    def handle_data(self, data):
        if self.card:
            self.card["text"] += data


def test_follow_up_database_constraints(services, ids):
    visit_id = services["visits"].request(
        ids["pacient.a"], ids["patient.a"], VisitRequestData("GENERAL", "VIDEO")
    )
    for change in [
        "reason=NULL",
        "reason='UNKNOWN'",
        "requested_at=NULL",
        "modality='UNKNOWN'",
        "scheduled_at=requested_at",
        "status='SCHEDULED'",
        "response_note='Premature response'",
        "doctor_id=999999",
        "record_id=999999",
    ]:
        with pytest.raises(IntegrityError):
            with services["sessions"].begin() as session:
                session.execute(
                    text(f"UPDATE medical_visit SET {change} WHERE id=:visit_id"),
                    {"visit_id": visit_id},
                )
    assert services["visits"].get_request(ids["metge.a"], visit_id)["status"] == "REQUESTED"


def test_home_cards_are_complete_semantic_links_without_nested_controls(client, login):
    login()
    parser = CardParser()
    parser.feed(client.get("/").get_data(as_text=True))
    assert len(parser.cards) == 6
    active = [c for c in parser.cards if c["tag"] == "a"]
    assert {c["attrs"]["href"] for c in active} == {
        "/health",
        "/medication",
        "/activities",
        "/contacts",
        "/messages",
    }
    for card in active:
        assert (
            card["attrs"].get("aria-label")
            in {"Salut", "Medicació", "Activitats", "Contactes", "Missatges"}
            and "h3" in card["children"]
            and "i" in card["children"]
            and "p" not in card["children"]  # Names/icons replace redundant descriptions.
        )
        assert not {"a", "button", "input"}.intersection(card["children"])
        assert "Disponible" not in card["text"] and "Obrir" not in card["text"]
    pending = [c for c in parser.cards if c["tag"] == "article"]
    assert len(pending) == 1 and "Videotrucades" in pending[0]["text"]
    assert all(
        c["attrs"].get("aria-disabled") == "true"
        and "href" not in c["attrs"]
        and "Pròximament" in c["text"]
        for c in pending
    )


def test_incremental_visit_migration_preserves_old_columns_intakes_and_constraints(tmp_path, clock):
    application = create_app(
        {
            "TESTING": True,
            "SECRET_KEY": "visit-migration",
            "SQLALCHEMY_DATABASE_URI": "sqlite:///" + (tmp_path / "visits.sqlite").as_posix(),
        },
        clock=clock,
    )
    with application.app_context():
        upgrade(revision="83f2d10a7c61")
        with db.engine.begin() as connection:
            seed_phase2(connection)
            connection.execute(
                text(
                    "INSERT INTO medication_intake (prescription_id,revision_id,scheduled_date,"
                    "scheduled_minute,scheduled_at,status,taken_at) "
                    "VALUES (1,1,'2026-12-04',480,90,'TAKEN',100)"
                )
            )
        with db.engine.connect() as connection:
            tables = set(inspect(connection).get_table_names()) - {"alembic_version"}
            columns = snapshot_columns(connection, tables)
            before = snapshot_rows(connection, columns)
        upgrade()
        upgrade()
        check()
        with db.engine.connect() as connection:
            assert snapshot_rows(connection, columns) == before
            assert connection.execute(
                text("SELECT purpose,modality,reason,requested_at FROM medical_visit")
            ).one() == ("INITIAL", "VIDEO", None, None)
            assert connection.execute(text("PRAGMA foreign_key_check")).all() == []
        for sql in [
            "UPDATE medical_visit SET purpose='INVALID'",
            "UPDATE medical_visit SET status='REQUESTED'",
            "UPDATE medical_visit SET modality='IN_PERSON'",
            "UPDATE medical_visit SET scheduled_at=NULL",
        ]:
            with pytest.raises(IntegrityError):
                with db.engine.begin() as connection:
                    connection.execute(text(sql))
        downgrade(revision="83f2d10a7c61")
        upgrade()
        check()
        db.session.remove()
        db.engine.dispose()
