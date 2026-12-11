import re

from smileyyhub import i18n
from smileyyhub.i18n import pick, t


def placeholders(text):
    return set(re.findall(r"{(\w+)}", text))


def test_both_languages_have_the_same_keys():
    assert set(i18n.STRINGS["en"]) == set(i18n.STRINGS["pl"])


def test_placeholders_match():
    for key, english in i18n.STRINGS["en"].items():
        assert placeholders(english) == placeholders(i18n.STRINGS["pl"][key]), key


def test_english_is_default_and_polish_switches():
    assert t("nav.library") == "Library"
    i18n.set_language("pl")
    assert t("nav.library") == "Biblioteka"
    assert t("library.subtitle", installed=2, running=1).startswith("Zainstalowane: 2")


def test_unknown_language_and_key_fall_back():
    i18n.set_language("de")
    assert i18n.language() == "en"
    assert t("no.such.key") == "no.such.key"


def test_pick_catalog_texts():
    assert pick({"en": "Hello", "pl": "Cześć"}) == "Hello"
    i18n.set_language("pl")
    assert pick({"en": "Hello", "pl": "Cześć"}) == "Cześć"
    assert pick({"en": "Only English"}) == "Only English"
    assert pick(None, "x") == "x"
