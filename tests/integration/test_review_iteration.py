"""P10 review: direct record access and additive persisted clinical examples."""

from datetime import timedelta

import pytest
from sqlalchemy import select

from scripts.seed_clinical import seed_clinical_samples
from scripts.seed_demo import seed_demo
from src.app.extensions import db
from src.app.interfaces.data import ProfileData
from src.app.interfaces.visits import VisitResponseData
from src.app.models import User
from tests.integration.test_medical_workflow import pending, post


def rows(app, services):
    with app.app_context(), services["sessions"]() as session:
        return {
            name: set(session.execute(select(table)).all())
            for name, table in db.metadata.tables.items()
        }


def test_patient_profile_read_edit_and_error_modes(client, login, profile_post):
    login()
    html = client.get("/profile").get_data(as_text=True)
    assert 'href="/profile?edit=1"' in html and "Editar perfil" in html
    assert 'name="name"' not in html and "Maria Garcia" in html
    assert 'href="/medical-record"' in html
    assert html.count("Configuració") == 1 and "Preferències de l'aplicació" not in html
    assert 'name="name"' in client.get("/profile?edit=1").get_data(as_text=True)
    invalid = profile_post(name="")
    assert invalid.status_code == 422 and 'id="name-errors"' in invalid.get_data(as_text=True)
    assert 'name="name"' in invalid.get_data(as_text=True)
    assert profile_post(name="Maria Editada").status_code == 303
    html = client.get("/profile").get_data(as_text=True)
    assert "Maria Editada" in html and 'name="name"' not in html


@pytest.mark.parametrize("status", ["DRAFT", "PENDING_REVIEW", "PENDING_TESTS", "VALIDATED"])
def test_direct_record_respects_state(app, client, login, services, ids, clock, status):
    account = "pacient.b" if status == "VALIDATED" else "pacient.a"
    if status in {"PENDING_REVIEW", "PENDING_TESTS"}:
        pending(services, ids, clock)
        if status == "PENDING_TESTS":
            services["records"].request_tests(ids["metge.a"], ids["patient.a"], "Proves fictícies")
    login(account)
    before = rows(app, services)
    response = client.get("/medical-record?patient_id=999999")
    if status == "DRAFT":
        assert response.status_code == 303 and response.location == "/medical-record/steps/1"
    else:
        assert response.status_code == 200
        html = response.get_data(as_text=True)
        assert "El meu registre mèdic" in html and 'class="record-summary"' in html
        assert 'name="diseases"' not in html and "Continuar el registre" not in html
        if status == "VALIDATED":
            assert "Tractament aprovat" in html and "Lunèvia (fictici)" in html
        assert client.get("/medical-record/steps/1").location == "/medical-record"
        assert post(client, "/medical-record/steps/1", source="/profile").status_code == 409
    assert rows(app, services) == before
    post(client, "/logout", source="/profile")
    login("metge.a")
    assert client.get("/medical-record").status_code == 403
    post(client, "/logout", source="/profile")
    assert client.get("/medical-record").status_code == 302


def test_review_seed_persisted_tasks_variety_and_preservation(app, services, ids, clock):
    before = rows(app, services)
    assert seed_clinical_samples(services["sessions"], clock) == 4
    after = rows(app, services)
    assert all(previous <= after[name] for name, previous in before.items())
    for doctor in ("metge.a", "metge.b"):
        dashboard = services["queries"].dashboard(ids[doctor])
        assert dashboard["pending"] == 1 and len(dashboard["visit_requests"]) == 4
        assert len(dashboard["alerts"]) == 2
        assert all(alert["status"] == "PENDING" for alert in dashboard["alerts"])
        approved = next(
            p for p in dashboard["patients"] if p["name"] in {"Carme Ferrer", "Ramon Costa"}
        )
        view = services["queries"].patient_view(ids[doctor], approved["id"])
        assert len(view["measurements"]) == 3
        assert not view["consent_granted"] and not view["monitoring_active"]
    with services["sessions"]() as session:
        actor = session.scalar(select(User.id).where(User.email == "pacient.c@example.test"))
    dashboard = services["queries"].dashboard(ids["metge.a"])
    patient = next(p["id"] for p in dashboard["patients"] if p["name"] == "Carme Ferrer")
    view = services["queries"].patient_view(actor, patient)
    assert view["prescriptions"][0]["dose"] == 0.5
    assert view["prescriptions"][0]["minutes"] == (450, 870, 1290)
    services["profile"].update(actor, ProfileData("Nom canviat", "123456789"))
    services["medication"].withdraw(ids["metge.a"], view["prescriptions"][0]["id"])
    services["alerts"].review(ids["metge.a"], dashboard["alerts"][0]["id"])
    services["visits"].schedule(
        ids["metge.a"],
        dashboard["visit_requests"][0]["id"],
        VisitResponseData(clock.now() + timedelta(days=4), "Visita de prova"),
    )
    changed = rows(app, services)
    clock.value += timedelta(days=10)
    assert seed_demo(services["sessions"], clock) == 0
    assert seed_clinical_samples(services["sessions"], clock) == 0
    assert seed_clinical_samples(services["sessions"], clock) == 0
    assert rows(app, services) == changed


def test_review_seed_collision_rolls_back_every_new_sample(app, services, clock):
    with services["sessions"].begin() as session:
        session.add(
            User(
                email="pacient.f@example.test",
                role="DOCTOR",
                name="Col·lisió fictícia",
                phone="123456789",
                password_hash="unused-test-hash",
                created_at=clock.now(),
            )
        )
    before = rows(app, services)
    with pytest.raises(ValueError, match="rol"):
        seed_clinical_samples(services["sessions"], clock)
    assert rows(app, services) == before
