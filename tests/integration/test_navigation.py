import re

import pytest


@pytest.mark.parametrize("account", ["pacient.a", "metge.a"])
def test_six_entries_and_common_navigation(client, login, account):
    """CA-M0-04 parcial: W1/W16 i estats honestos sense dades mèdiques inventades."""
    login(account)
    response = client.get("/")
    text = response.get_data(as_text=True)
    # Explicit product correction: six entries belong to patients; doctors use W14.
    if account == "pacient.a":
        for title in (
            "Contactes",
            "Missatges",
            "Videotrucades",
            "Salut",
            "Medicació",
            "Activitats",
        ):
            assert f"<h3>{title}</h3>" in text
        assert text.count("Pròximament") == 1
        assert 'href="/contacts"' in text and 'href="/messages"' in text
        assert 'href="/activities"' in text
        assert 'href="/medication"' in text and 'href="/health"' in text
        assert "El teu dia" in text
        assert text.index('class="module-grid"') < text.index('id="day-summary"')
        assert 'class="welcome-panel"' not in text
        assert "No tens preses programades per avui" not in text  # Summary omits absent data.
    else:
        assert "Pacients assignats" in text and "Registres pendents" in text
        assert "Maria Garcia" in text and "Pere Vidal" not in text
        assert "Tractament" in text and "<h3>Activitats</h3>" not in text
    assert "Previst per a V1" not in text and "Encara no operatiu" not in text
    for path in ("/", "/profile", "/notices"):
        html = client.get(path).get_data(as_text=True)
        assert 'lang="ca"' in html and "Navegació principal" in html
        assert 'aria-current="page"' in html and 'href="#main"' in html
        assert "https://" not in html  # Recursos frontend exclusivament locals.
    assert "No hi ha avisos de salut" in client.get("/notices").get_data(as_text=True)
    for path in re.findall(r'(?:src|href)="(/static/[^"]+)"', text):
        with client.get(path) as asset:
            assert asset.status_code == 200 and len(asset.data) > 20
    assert client.get("/medication").status_code == (200 if account == "pacient.a" else 403)
    assert client.get("/health").status_code == (200 if account == "pacient.a" else 403)
    assert client.get("/medical").status_code == (200 if account == "metge.a" else 403)
