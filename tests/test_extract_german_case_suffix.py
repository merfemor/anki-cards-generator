import pytest

from app.german_data_extract import extract_note_suffix


@pytest.mark.parametrize("case", ["Akk", "Dat", "Gen"])
@pytest.mark.parametrize(
    "suffix_template",
    ["+{case}", "(+{case})", "(+ {case})", "(+{case}.)", "+{case}.", "+ {case}."],
)
def test_extract_note_suffix_normalizes_case_note(case, suffix_template):
    phrase = f"Angst haben vor {suffix_template.format(case=case)}"

    assert extract_note_suffix(phrase) == ("Angst haben vor", f"(+ {case}.)")
