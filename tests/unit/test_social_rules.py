import pytest

from src.app.services.errors import InvalidData
from src.app.services.social import normalize_message


@pytest.mark.parametrize("body", [None, 42, "", " \n\t", "\u00a0", "x" * 2001, "Hola\x00adeu"])
def test_reject_invalid_or_invisible_messages(body):
    with pytest.raises(InvalidData):
        normalize_message(body)


@pytest.mark.parametrize(
    "body", ["à" * 2000, "👋" * 2000, "Hola\nCom estàs?", "<b>Text literal</b>"]
)
def test_preserve_unicode_multiline_and_literal_markup(body):
    assert normalize_message(body) == body


def test_trim_edges_and_apply_limit_before_trim():
    assert normalize_message("  Hola!\n") == "Hola!"
    with pytest.raises(InvalidData):
        normalize_message(" " * 2000 + "a")
