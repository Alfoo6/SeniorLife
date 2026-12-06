from datetime import date

import pytest

from src.app import create_app
from src.app.interfaces.data import ProfileData
from src.app.models import Patient, User
from src.app.services.errors import InvalidData


def test_profile_persists_new_session_and_app(
    app, client, login, profile_post, services, ids, clock
):
    """CA-M0-03: persistència real després d'una nova sessió i instància."""
    login()
    response = profile_post(name="Maria Prova", phone="+34930000123", birth_date="1951-04-20")
    assert response.status_code == 303
    with services["sessions"]() as session:
        user = session.get(User, ids["pacient.a"])
        assert (user.name, user.phone, user.birth_date) == (
            "Maria Prova",
            "+34930000123",
            date(1951, 4, 20),
        )
    restarted = create_app(dict(app.config), clock=clock)
    assert (
        restarted.extensions["seniorlife"]["profile"].get(ids["pacient.a"]).data.name
        == "Maria Prova"
    )
    new_client = restarted.test_client()
    from tests.conftest import csrf_token

    token = csrf_token(new_client.get("/login"))
    response = new_client.post(
        "/login",
        data={
            "csrf_token": token,
            "email": "pacient.a@example.test",
            "password": "SeniorLifeDemo!13",
        },
    )
    assert response.status_code == 303
    assert "Maria Prova" in new_client.get("/profile").get_data(as_text=True)
    with restarted.app_context():
        from src.app.extensions import db

        db.engine.dispose()


@pytest.mark.parametrize(
    "changes,field",
    [
        ({"name": "   "}, "name"),
        ({"name": "x" * 121}, "name"),
        ({"phone": "123"}, "phone"),
        ({"phone": "+1234567890123456"}, "phone"),
        ({"phone": "123 abc 456"}, "phone"),
        ({"birth_date": "2099-01-01"}, "birth_date"),
        ({"birth_date": "not-a-date"}, "birth_date"),
    ],
)
def test_invalid_profile_no_changes(login, profile_post, services, ids, changes, field):
    login()
    before = services["profile"].get(ids["pacient.a"])
    response = profile_post(**changes)
    assert response.status_code == 422
    assert f'id="{field}-errors"' in response.get_data(as_text=True)
    if changes.get("birth_date") == "not-a-date":
        assert "Escriu una data de naixement vàlida." in response.get_data(as_text=True)
    assert services["profile"].get(ids["pacient.a"]) == before


def test_doctor_requires_phone_form_and_service(client, login, profile_post, services, ids):
    login("metge.a")
    before = services["profile"].get(ids["metge.a"])
    response = profile_post(phone="")
    assert response.status_code == 422
    assert "obligatori per al metge" in response.get_data(as_text=True)
    with pytest.raises(InvalidData):
        services["profile"].update(ids["metge.a"], ProfileData("Doctor", None))
    assert services["profile"].get(ids["metge.a"]) == before
    assert profile_post(phone="+34930000124").status_code == 303
    assert "Data de naixement" not in client.get("/profile").get_data(as_text=True)
    with pytest.raises(InvalidData):
        services["profile"].update(
            ids["metge.a"], ProfileData("Doctor", "+34930000124", date(1970, 1, 1))
        )


def test_patient_optional_phone_and_cancel(client, login, profile_post, services, ids):
    login()
    assert profile_post(name="Maria Sense Telèfon", phone="").status_code == 303
    before = services["profile"].get(ids["pacient.a"])
    assert before.data.phone is None
    # Cancel·lar és GET: fins i tot paràmetres manipulats no desen cap camp.
    response = client.get("/profile?edit=1&name=Canvi+no+desat")
    assert response.status_code == 200
    assert 'href="/profile">Cancel·lar' in response.get_data(as_text=True)
    assert services["profile"].get(ids["pacient.a"]) == before


@pytest.mark.parametrize(
    "field,value",
    [
        ("role", "DOCTOR"),
        ("doctor_id", "2"),
        ("user_id", "4"),
        ("email", "intrus@example.test"),
        ("patient_id", "2"),
    ],
)
def test_tampering_denied(client, login, profile_post, services, ids, field, value):
    """CA-M0-02 parcial: el client no pot elevar rol ni reassignar el compte."""
    login()
    before = services["profile"].get(ids["pacient.a"])
    assert profile_post(**{field: value}).status_code == 403
    assert client.get(f"/profile/{ids['pacient.b']}").status_code == 404
    assert client.get("/profile/999999").status_code == 404
    assert services["profile"].get(ids["pacient.a"]) == before
    with services["sessions"]() as session:
        patient = session.get(Patient, ids["patient.a"])
        assert patient.doctor_id == ids["metge.a"]


def test_html_escaped_and_query_id_cannot_select_another_profile(client, login, profile_post):
    login()
    assert profile_post(name="<script>alert(1)</script>").status_code == 303
    text = client.get("/profile?user_id=4").get_data(as_text=True)
    assert "&lt;script&gt;" in text and "<script>alert(1)</script>" not in text
    assert "Pere Vidal" not in text
