import pytest

from app.german_data_extract import expand_german_case_abbreviations


@pytest.mark.parametrize(
    ("text", "expected"),
    [
        ("jdm etw geben und jdn sehen", "jemandem etwas geben und jemanden sehen"),
        ("(jdm), jdn!", "(jemandem), jemanden!"),
        ("Jdm helfen; Jdn treffen", "Jemandem helfen; Jemanden treffen"),
        ("jdm. jdn. etw.", "jemandem jemanden etwas"),
        ("jdmx and ajdn and etwy", "jdmx and ajdn and etwy"),
    ],
)
def test_expand_german_case_abbreviations(text: str, expected: str):
    assert expand_german_case_abbreviations(text) == expected
