from datetime import timedelta
from uuid import uuid4

import pytest
from flask_migrate import check, downgrade, upgrade
from sqlalchemy import event, inspect, select, text
from sqlalchemy.exc import IntegrityError

from scripts.seed_clinical import seed_clinical_samples
from scripts.seed_demo import seed_demo
from scripts.seed_social import seed_social
from src.app import create_app
from src.app.extensions import db
from src.app.models import Message, Patient
from src.app.services.errors import Conflict, Forbidden, InvalidData, NotFound, PreconditionFailed
from tests.conftest import csrf_token
from tests.historical_data import snapshot_columns, snapshot_rows


def pair(services, ids, mutual=True):
    social = services["social"]
    with services["sessions"]() as session:
        a = session.get(Patient, ids["patient.a"])
        b = session.get(Patient, ids["patient.b"])
        a_code, b_code = a.contact_code, b.contact_code
    ab = social.add(ids["pacient.a"], b_code)
    ba = social.add(ids["pacient.b"], a_code) if mutual else None
    return ab, ba


def snapshot(services):
    with services["sessions"]() as session:
        return {
            name: session.execute(select(table)).all() for name, table in db.metadata.tables.items()
        }


def authenticate(client, account):
    token = csrf_token(client.get("/login"))
    return client.post(
        "/login",
        data={
            "email": account + "@example.test",
            "password": "SeniorLifeDemo!13",
            "csrf_token": token,
        },
    )


def send_http(client, conversation, body, key=None):
    page = client.get(f"/messages/{conversation}")
    return client.post(
        f"/messages/{conversation}/send",
        data={"body": body, "submission_key": key or uuid4().hex, "csrf_token": csrf_token(page)},
    )


def test_contact_private_discovery_and_mutual_consent(services, ids):
    s = services["social"]
    code = s.contacts(ids["pacient.b"])["me"]["code"]
    me = s.contacts(ids["pacient.a"])["me"]
    assert s.find(ids["pacient.a"], code.lower())["name"] == "Pere Vidal"
    assert set(s.find(ids["pacient.a"], code)) == {"id", "name", "code", "added"}
    for query in ("", "Pere", "pacient.b@example.test", "%", me["code"], "SL-000000000000"):
        assert s.find(ids["pacient.a"], query) is None
    ab, _ = pair(services, ids, mutual=False)
    assert s.contacts(ids["pacient.b"])["contacts"] == []
    with pytest.raises(PreconditionFailed):
        s.start(ids["pacient.a"], ab)
    assert s.detail(ids["pacient.a"], ab)["mutual"] is False
    assert s.add(ids["pacient.a"], code) == ab
    assert len(s.contacts(ids["pacient.a"], "PERE")["contacts"]) == 1
    assert s.contacts(ids["pacient.a"], "%")["contacts"] == []
    with pytest.raises(NotFound):
        s.add(ids["pacient.a"], me["code"])


def test_message_exchange_order_read_race_and_removal(services, ids, clock):
    s = services["social"]
    ab, ba = pair(services, ids)
    c = s.start(ids["pacient.a"], ab)
    assert s.start(ids["pacient.b"], ba) == c
    first = s.send(ids["pacient.a"], c, "Bon dia", uuid4().hex)
    second = s.send(ids["pacient.b"], c, "Hola!", uuid4().hex)
    # Equal timestamps are stable by id. Reads never write or clear badges.
    before = snapshot(services)
    assert [m["id"] for m in s.thread(ids["pacient.a"], c)["messages"]] == [first, second]
    assert s.unread_count(ids["pacient.a"]) == 1
    assert s.unread_count(ids["pacient.b"]) == 1
    assert snapshot(services) == before
    third = s.send(ids["pacient.b"], c, "Un altre", uuid4().hex)
    clock.value += timedelta(minutes=1)
    s.mark_read(ids["pacient.a"], c, second)
    assert s.unread_count(ids["pacient.a"]) == 1
    with services["sessions"]() as session:
        assert session.get(Message, first).read_at is None  # Own message is never read by sender.
        assert session.get(Message, second).read_at == clock.now()
        assert session.get(Message, third).read_at is None
    before = snapshot(services)
    clock.value += timedelta(minutes=1)
    s.mark_read(ids["pacient.a"], c, second)
    assert snapshot(services) == before
    s.remove(ids["pacient.a"], ab)
    assert len(s.thread(ids["pacient.a"], c)["messages"]) == 3
    assert not s.thread(ids["pacient.b"], c)["can_send"]
    s.mark_read(ids["pacient.a"], c, third)
    assert s.unread_count(ids["pacient.a"]) == 0
    for actor in ("pacient.a", "pacient.b"):
        with pytest.raises(PreconditionFailed):
            s.send(ids[actor], c, "Bloquejat", uuid4().hex)
    before = snapshot(services)
    s.remove(ids["pacient.a"], ab)
    assert snapshot(services) == before
    code = s.contacts(ids["pacient.b"])["me"]["code"]
    assert s.add(ids["pacient.a"], code) == ab
    assert s.start(ids["pacient.a"], ab) == c


@pytest.mark.parametrize("body", ["", " \n\t ", "x" * 2001, "abc\x00def", None])
def test_invalid_message_rollback(services, ids, body):
    ab, _ = pair(services, ids)
    c = services["social"].start(ids["pacient.a"], ab)
    before = snapshot(services)
    with pytest.raises(InvalidData):
        services["social"].send(ids["pacient.a"], c, body, uuid4().hex)
    assert snapshot(services) == before


def test_message_retry_and_maximum(services, ids):
    s = services["social"]
    ab, _ = pair(services, ids)
    c, key = s.start(ids["pacient.a"], ab), uuid4().hex
    sent = s.send(ids["pacient.a"], c, "x" * 2000, key)
    assert s.send(ids["pacient.a"], c, "x" * 2000, key) == sent
    before = snapshot(services)
    with pytest.raises(Conflict):
        s.send(ids["pacient.a"], c, "canvi", key)
    with pytest.raises(InvalidData):
        s.send(ids["pacient.a"], c, "hola", "bad-key")
    assert snapshot(services) == before


def test_http_two_accounts_persistence_escape_and_csrf(app, client, login, services, ids):
    ab, _ = pair(services, ids)
    login()
    c = services["social"].start(ids["pacient.a"], ab)
    other = app.test_client()
    authenticate(other, "pacient.b")
    body = '<script>alert("x")</script>\nHola & adeu'
    assert send_http(client, c, body).status_code == 303
    assert send_http(other, c, "Resposta real").status_code == 303
    page = client.get(f"/messages/{c}")
    html = page.get_data(as_text=True)
    assert "&lt;script&gt;" in html and body not in html
    assert "Resposta real" in html and "message-sent" in html and "message-received" in html
    assert "2 nous" not in html and "1 nou" in html
    assert "1 missatge nou" in client.get("/").get_data(as_text=True)
    before = snapshot(services)
    for path in (
        f"/messages/{c}/send",
        f"/messages/{c}/read",
        f"/messages/start/{ab}",
        "/contacts/find",
        "/contacts/add",
        f"/contacts/{ab}/remove",
    ):
        assert client.post(path, data={}).status_code == 400
    assert snapshot(services) == before
    through = services["social"].thread(ids["pacient.a"], c)["through_id"]
    assert (
        client.post(
            f"/messages/{c}/read", data={"through_id": through, "csrf_token": csrf_token(page)}
        ).status_code
        == 303
    )
    assert "1 missatge nou" not in client.get("/").get_data(as_text=True)
    # Recreate factory and engine against the same isolated database: real persistence.
    second_app = create_app(dict(app.config))
    second_services = second_app.extensions["seniorlife"]
    assert [
        m["body"] for m in second_services["social"].thread(ids["pacient.b"], c)["messages"]
    ] == [body, "Resposta real"]
    assert second_services["social"].unread_count(ids["pacient.a"]) == 0
    with second_app.app_context():
        db.session.remove()
        db.engine.dispose()


def test_foreign_resources_and_forged_fields(app, client, login, services, ids, clock):
    seed_clinical_samples(services["sessions"], clock)
    ab, ba = pair(services, ids)
    c = services["social"].start(ids["pacient.a"], ab)
    services["social"].send(ids["pacient.a"], c, "Privat", uuid4().hex)
    third = app.test_client()
    authenticate(third, "pacient.c")
    before = snapshot(services)
    token = csrf_token(third.get("/contacts/find"))
    for path in (f"/contacts/{ab}", f"/contacts/{ba}", f"/messages/{c}", "/messages/999999"):
        assert third.get(path).status_code == 404
    for path, data in (
        (f"/contacts/{ab}/remove", {"confirm": "y"}),
        (f"/messages/start/{ab}", {}),
        (f"/messages/{c}/send", {"body": "espia", "submission_key": uuid4().hex}),
        (f"/messages/{c}/read", {"through_id": 1}),
    ):
        assert third.post(path, data={**data, "csrf_token": token}).status_code == 404
    login()
    token = csrf_token(client.get("/contacts/find"))
    for path, data in (
        (f"/messages/{c}/send", {"sender_id": ids["pacient.b"]}),
        (f"/messages/{c}/read", {"patient_id": ids["patient.b"]}),
        (f"/contacts/{ab}/remove", {"owner_id": ids["patient.b"]}),
        (f"/messages/start/{ab}", {"peer_id": ids["patient.b"]}),
        ("/contacts/add", {"user_id": ids["pacient.b"]}),
    ):
        assert client.post(path, data={**data, "csrf_token": token}).status_code == 403
    assert snapshot(services) == before
    for path in ("/contacts", "/contacts/find", f"/contacts/{ab}", "/messages", f"/messages/{c}"):
        assert app.test_client().get(path).location.endswith("/login")
    doctor = app.test_client()
    authenticate(doctor, "metge.a")
    for path in ("/contacts", "/contacts/find", f"/contacts/{ab}", "/messages", f"/messages/{c}"):
        assert doctor.get(path).status_code == 403
    doctor_token = csrf_token(doctor.get("/profile"))
    for path, data in (
        (f"/messages/{c}/send", {"body": "x", "submission_key": uuid4().hex}),
        (f"/messages/{c}/read", {"through_id": 1}),
        (f"/contacts/{ab}/remove", {"confirm": "y"}),
        (
            "/contacts/add",
            {"confirm": "y", "code": services["social"].contacts(ids["pacient.b"])["me"]["code"]},
        ),
    ):
        assert doctor.post(path, data={**data, "csrf_token": doctor_token}).status_code == 403
    assert snapshot(services) == before


def test_contact_http_confirmation_search_and_empty(client, login, services, ids):
    login()
    assert "Encara no tens contactes" in client.get("/contacts").get_data(as_text=True)
    assert "Comença una conversa" in client.get("/messages").get_data(as_text=True)
    code = services["social"].contacts(ids["pacient.b"])["me"]["code"]
    token = csrf_token(client.get("/contacts/find"))
    found = client.post("/contacts/find", data={"code": code, "csrf_token": token})
    assert "Pere Vidal" in found.get_data(as_text=True)
    assert "pacient.b@example.test" not in found.get_data(as_text=True)
    before = snapshot(services)
    assert client.post("/contacts/add", data={"code": code, "csrf_token": token}).status_code == 422
    assert snapshot(services) == before
    added = client.post("/contacts/add", data={"code": code, "confirm": "y", "csrf_token": token})
    assert added.status_code == 303
    contact_path = added.location
    before = snapshot(services)
    assert client.post(contact_path + "/remove", data={"csrf_token": token}).status_code == 422
    assert snapshot(services) == before
    assert (
        client.post(
            contact_path + "/remove", data={"confirm": "y", "csrf_token": token}
        ).status_code
        == 303
    )
    assert "Encara no tens contactes" in client.get("/contacts").get_data(as_text=True)
    assert client.get(contact_path).status_code == 404


def test_http_start_validation_and_read_receipts(client, login, services, ids):
    ab, _ = pair(services, ids)
    login()
    token = csrf_token(client.get("/contacts/find"))
    assert client.post("/contacts/find", data={"code": "", "csrf_token": token}).status_code == 422
    started = client.post(f"/messages/start/{ab}", data={"csrf_token": token})
    assert started.status_code == 303
    c = int(started.location.rsplit("/", 1)[1])
    assert (
        client.post(f"/messages/start/{ab}", data={"csrf_token": token}).location
        == started.location
    )
    assert send_http(client, c, "Missatge HTTP").status_code == 303
    for body, key in (
        ("  ", uuid4().hex),
        ("x" * 2001, uuid4().hex),
        ("text\x00nul", uuid4().hex),
        ("text", "a" * 32 + "\n"),
    ):
        response = send_http(client, c, body, key)
        assert response.status_code == 422
        assert "Revisa les dades" in response.get_data(as_text=True)
        assert f'data-refresh-url="/messages/{c}"' in response.get_data(as_text=True)
    before = snapshot(services)
    assert (
        client.post(f"/messages/{c}/read", data={"csrf_token": token, "through_id": -1}).status_code
        == 422
    )
    assert (
        client.post(
            f"/messages/{c}/read",
            data={"csrf_token": token, "through_id": 0},
            headers={"X-Read-Receipt": "1"},
        ).status_code
        == 204
    )
    assert snapshot(services) == before


def test_seed_preserves_all_rows_and_user_decisions(services, ids, clock):
    seed_clinical_samples(services["sessions"], clock)
    seed_social(services["sessions"], clock)
    s = services["social"]
    assert len(s.contacts(ids["pacient.a"])["contacts"]) == 5
    assert len(s.conversations(ids["pacient.a"])) == 5
    assert s.unread_count(ids["pacient.a"]) == 5
    c = s.conversations(ids["pacient.a"])[0]
    s.mark_read(ids["pacient.a"], c["id"], s.thread(ids["pacient.a"], c["id"])["through_id"])
    contact = s.contacts(ids["pacient.a"])["contacts"][0]
    s.remove(ids["pacient.a"], contact["contact_id"])
    with services["sessions"].begin() as session:
        session.execute(text("UPDATE message SET body='Canvi conservat' WHERE id=1"))
    before = snapshot(services)
    clock.value += timedelta(days=20)
    for _ in range(2):
        seed_demo(services["sessions"], clock)
        seed_clinical_samples(services["sessions"], clock)
        seed_social(services["sessions"], clock)
    assert snapshot(services) == before


def test_social_transaction_failure_rolls_back(app, services, ids, clock):
    seed_clinical_samples(services["sessions"], clock)
    before = snapshot(services)
    with app.app_context():

        def fail(connection, cursor, statement, params, context, many):
            if statement.startswith("INSERT INTO message"):
                raise RuntimeError("Injected storage error")

        event.listen(db.engine, "before_cursor_execute", fail)
        try:
            with pytest.raises(RuntimeError):
                seed_social(services["sessions"], clock)
        finally:
            event.remove(db.engine, "before_cursor_execute", fail)
    assert snapshot(services) == before


@pytest.mark.parametrize("existing", [False, True])
def test_social_migration_preserves_existing_database(tmp_path, clock, existing):
    app = create_app(
        {
            "TESTING": True,
            "SECRET_KEY": "social-migration-test",
            "SQLALCHEMY_DATABASE_URI": "sqlite:///" + (tmp_path / "migration.sqlite").as_posix(),
        },
        clock=clock,
    )
    with app.app_context():
        if existing:
            upgrade(revision="ca0e578fe714")
            # Use historical SQL: the current Patient model contains the new column.
            with db.engine.begin() as conn:
                conn.execute(
                    text(
                        "INSERT INTO user(id,email,password_hash,role,name,phone,created_at) "
                        "VALUES "
                        "(1,'d@test','unchanged','DOCTOR','Metge','123456789',1),"
                        "(2,'p@test','unchanged','PATIENT','Persona',NULL,2)"
                    )
                )
                conn.execute(text("INSERT INTO patient(id,user_id,doctor_id) VALUES (1,2,1)"))
                conn.execute(
                    text(
                        "INSERT INTO interest_group(id,name,category,description) "
                        "VALUES (1,'Grup','ART','Text conservat')"
                    )
                )
                conn.execute(
                    text(
                        "INSERT INTO group_membership(id,patient_id,group_id,joined_at,left_at) "
                        "VALUES (1,1,1,1,2)"
                    )
                )
                columns = snapshot_columns(
                    conn, [t for t in inspect(conn).get_table_names() if t != "alembic_version"]
                )
                before = snapshot_rows(conn, columns)
        upgrade()
        upgrade()
        check()
        with db.engine.connect() as conn:
            assert conn.execute(text("PRAGMA foreign_key_check")).all() == []
            assert conn.scalar(text("SELECT count(*) FROM message")) == 0
            if existing:
                # Schema version changes, old business columns and rows do not.
                columns.pop("alembic_version", None)
                before.pop("alembic_version", None)
                assert snapshot_rows(conn, columns) == before
                assert conn.scalar(text("SELECT contact_code FROM patient")).startswith("SL-")
        downgrade(revision="ca0e578fe714")
        upgrade()
        check()
        db.session.remove()
        db.engine.dispose()


def test_social_database_constraints(services, ids):
    ab, _ = pair(services, ids)
    c = services["social"].start(ids["pacient.a"], ab)
    services["social"].send(ids["pacient.a"], c, "Text", uuid4().hex)
    mutations = [
        "UPDATE contact SET peer_id=owner_id",
        "UPDATE contact SET peer_id=999999",
        "UPDATE contact SET removed_at=0",
        "UPDATE conversation SET high_id=low_id",
        "UPDATE conversation SET low_id=999999",
        "UPDATE message SET body=''",
        "UPDATE message SET body='" + "x" * 2001 + "'",
        "UPDATE message SET conversation_id=999999",
        "UPDATE message SET sender_id=999999",
        "UPDATE message SET read_at=0",
        "INSERT INTO contact(owner_id,peer_id,added_at) "
        "SELECT owner_id,peer_id,added_at FROM contact",
        "INSERT INTO conversation(low_id,high_id,created_at) "
        "SELECT low_id,high_id,created_at FROM conversation",
        "INSERT INTO message(conversation_id,sender_id,body,sent_at,submission_key) "
        "SELECT conversation_id,sender_id,body,sent_at,submission_key FROM message",
        "UPDATE patient SET contact_code=(SELECT contact_code FROM patient LIMIT 1)",
    ]
    for sql in mutations:
        with pytest.raises(IntegrityError), services["sessions"].begin() as session:
            session.execute(text(sql))


def test_service_role_and_identifier_guards(services, ids):
    s = services["social"]
    ab, ba = pair(services, ids)
    c = s.start(ids["pacient.a"], ab)
    s.send(ids["pacient.a"], c, "Hola", uuid4().hex)
    before = snapshot(services)
    for operation in (
        lambda: s.contacts(ids["metge.a"]),
        lambda: s.find(ids["metge.a"], "SL-000000000000"),
        lambda: s.detail(ids["pacient.a"], ba),
        lambda: s.remove(ids["pacient.a"], ba),
        lambda: s.start(ids["pacient.a"], ba),
        lambda: s.thread(ids["pacient.a"], 999999),
        lambda: s.mark_read(ids["pacient.a"], c, 999999),
    ):
        with pytest.raises((Forbidden, NotFound)):
            operation()
    for through in (-1, "1", True):
        with pytest.raises(InvalidData):
            s.mark_read(ids["pacient.a"], c, through)
    with pytest.raises(InvalidData):
        s.contacts(ids["pacient.a"], "x" * 121)
    assert snapshot(services) == before
