import pytest

from app.german_anki_generate import shorten_german_noun_plural_form_for_anki_card


class TestGermanShortenPluralForm:
    @pytest.mark.parametrize(
        ("singular", "plural", "expected"),
        [
            ("Wohnung", "Wohnungen", "-en"),
            ("Zeugnis", "Zeugnisse", "-se"),
            ("Lehrer", "Lehrer", "="),
            ("Apfel", "Äpfel", "die Äpfel"),
        ],
    )
    def test_shorten_german_noun_plural_form(self, singular: str, plural: str, expected: str):
        assert shorten_german_noun_plural_form_for_anki_card(singular, plural) == expected
