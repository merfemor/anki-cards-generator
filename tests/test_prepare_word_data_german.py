from typing import Final

import pytest
from base.base_endpoint_test import BaseEndpointTest
from stubs.stub_llm_provider import STANDARD_RESPONSE_STUB

from app.german_data_extract import GermanNounProperties, GermanWordData, PartOfSpeech
from app.german_noun_properties import GermanNounGenus

sentence_example_stub_text: Final[str] = STANDARD_RESPONSE_STUB
word_translated_stub: Final[str] = "_"


class TestGermanPrepareDataEndpoint(BaseEndpointTest):
    @pytest.mark.parametrize("word", ["$", ".", ",", "-"])
    def test_non_word(self, word: str) -> None:
        response = self.do_post_generate_word_data({"word": word, "language": "de"})
        assert response.status_code == 400

    def test_noun_feminine(self) -> None:
        expected = GermanWordData(
            raw_word="Katze",
            word="Katze",
            pos_tag="NN",
            part_of_speech=PartOfSpeech.Noun,
            translated_en=word_translated_stub,
            translated_ru=word_translated_stub,
            noun_properties=GermanNounProperties(
                singular_form="Katze", plural_form="Katzen", genus=GermanNounGenus.Feminine
            ),
            sentence_example=sentence_example_stub_text,
            sentence_example_translated_en=word_translated_stub,
        )
        assert expected == self.extract_word_data("Katze")

    def test_noun_no_plural(self) -> None:
        expected = GermanWordData(
            raw_word="Schnee",
            word="Schnee",
            pos_tag="NN",
            part_of_speech=PartOfSpeech.Noun,
            translated_en=word_translated_stub,
            translated_ru=word_translated_stub,
            noun_properties=GermanNounProperties(
                singular_form="Schnee", plural_form="", genus=GermanNounGenus.Masculine
            ),
            sentence_example=sentence_example_stub_text,
            sentence_example_translated_en=word_translated_stub,
        )
        assert expected == self.extract_word_data("Schnee")

    def test_noun_two_plural(self) -> None:
        expected = GermanWordData(
            raw_word="Band",
            word="Band",
            pos_tag="NN",
            part_of_speech=PartOfSpeech.Noun,
            translated_en=word_translated_stub,
            translated_ru=word_translated_stub,
            noun_properties=GermanNounProperties(
                singular_form="Band", plural_form="Bänder", genus=GermanNounGenus.Neuter
            ),
            sentence_example=sentence_example_stub_text,
            sentence_example_translated_en=word_translated_stub,
        )
        assert expected == self.extract_word_data("Band")

    def test_noun_two_meanings_with_different_genus(self) -> None:
        # "Kiefer" can mean both "jaw" and "pine", with masculine and feminine articles respectively.
        actual = self.extract_word_data("Kiefer")

        assert actual.raw_word == "Kiefer"
        assert actual.word == "Kiefer"
        assert actual.noun_properties is not None
        assert actual.noun_properties.genus in {GermanNounGenus.Masculine, GermanNounGenus.Feminine}

    def test_noun_no_singular(self) -> None:
        expected = GermanWordData(
            raw_word="Ferien",
            word="Ferien",
            pos_tag="NN",
            part_of_speech=PartOfSpeech.Noun,
            translated_en=word_translated_stub,
            translated_ru=word_translated_stub,
            noun_properties=GermanNounProperties(singular_form="", plural_form="Ferien", genus=GermanNounGenus.Plural),
            sentence_example=sentence_example_stub_text,
            sentence_example_translated_en=word_translated_stub,
        )
        assert expected == self.extract_word_data("Ferien")

    def test_noun_ambiguity_with_verb(self) -> None:
        expected = GermanWordData(
            raw_word="Schwimmen",
            word="Schwimmen",
            pos_tag="NNI",
            part_of_speech=PartOfSpeech.Noun,
            translated_en=word_translated_stub,
            translated_ru=word_translated_stub,
            noun_properties=GermanNounProperties(
                singular_form="Schwimmen", plural_form="", genus=GermanNounGenus.Neuter
            ),
            sentence_example=sentence_example_stub_text,
            sentence_example_translated_en=word_translated_stub,
        )
        assert expected == self.extract_word_data("Schwimmen")

    def test_verb(self) -> None:
        expected = GermanWordData(
            raw_word="schlafen",
            word="schlafen",
            pos_tag="VV(INF)",
            part_of_speech=PartOfSpeech.Verb,
            translated_en="to " + word_translated_stub,
            translated_ru=word_translated_stub,
            noun_properties=None,
            sentence_example=sentence_example_stub_text,
            sentence_example_translated_en=word_translated_stub,
        )
        assert expected == self.extract_word_data("schlafen")

    def test_adjective(self) -> None:
        expected = GermanWordData(
            raw_word="lustig",
            word="lustig",
            pos_tag="ADJ(D)",
            part_of_speech=PartOfSpeech.Other,
            translated_en=word_translated_stub,
            translated_ru=word_translated_stub,
            noun_properties=None,
            sentence_example=sentence_example_stub_text,
            sentence_example_translated_en=word_translated_stub,
        )
        assert expected == self.extract_word_data("lustig")

    def test_subordinating_conjunction(self) -> None:
        expected = GermanWordData(
            raw_word="obgleich",
            word="obgleich",
            pos_tag="KOUS",
            part_of_speech=PartOfSpeech.Other,
            translated_en=word_translated_stub,
            translated_ru=word_translated_stub,
            noun_properties=None,
            sentence_example=sentence_example_stub_text,
            sentence_example_translated_en=word_translated_stub,
        )
        assert expected == self.extract_word_data("obgleich")

    def test_coordinating_conjunction(self) -> None:
        expected = GermanWordData(
            raw_word="und",
            word="und",
            pos_tag="KON",
            part_of_speech=PartOfSpeech.Other,
            translated_en=word_translated_stub,
            translated_ru=word_translated_stub,
            noun_properties=None,
            sentence_example=sentence_example_stub_text,
            sentence_example_translated_en=word_translated_stub,
        )
        assert expected == self.extract_word_data("und")

    def test_adverb(self) -> None:
        expected = GermanWordData(
            raw_word="gerade",
            word="gerade",
            pos_tag="ADV",
            part_of_speech=PartOfSpeech.Other,
            translated_en=word_translated_stub,
            translated_ru=word_translated_stub,
            noun_properties=None,
            sentence_example=sentence_example_stub_text,
            sentence_example_translated_en=word_translated_stub,
        )
        assert expected == self.extract_word_data("gerade")

    def test_with_hint(self) -> None:
        word_data = self.do_post_and_parse(
            "/api/generateWordData",
            {"word": "lustig", "hints": {"translated_ru": "смешной, весёлый"}, "language": "de"},
            GermanWordData,
        )
        assert word_data.raw_word == "lustig"
        assert word_data.word == "lustig"
        assert word_data.translated_ru == "смешной, весёлый"
        assert word_data.sentence_example == sentence_example_stub_text
        assert word_data.sentence_example_translated_en == word_translated_stub

    def test_preposition(self) -> None:
        expected = GermanWordData(
            raw_word="durch",
            word="durch",
            pos_tag="APPR",
            part_of_speech=PartOfSpeech.Other,
            translated_en=word_translated_stub,
            translated_ru=word_translated_stub,
            noun_properties=None,
            sentence_example=sentence_example_stub_text,
            sentence_example_translated_en=word_translated_stub,
        )
        assert expected == self.extract_word_data("durch")

    # Other examples: Selbsteinschätzung, Klimmzugstange, Berufseinstieg, Erachten, Achterbahnfahren, Freiklettern, Tiefseetauschen, Eisbaden, Fallschirmspringen.
    def test_noun_not_found_in_dictionary(self) -> None:
        expected = GermanWordData(
            raw_word="Kuddelmuddelkiste",
            word="Kuddelmuddelkiste",
            pos_tag="NN",
            part_of_speech=PartOfSpeech.Noun,
            translated_en=word_translated_stub,
            translated_ru=word_translated_stub,
            noun_properties=None,
            sentence_example=sentence_example_stub_text,
            sentence_example_translated_en=word_translated_stub,
        )
        assert expected == self.extract_word_data("Kuddelmuddelkiste")

    def test_noun_with_article_given(self) -> None:
        expected = GermanWordData(
            raw_word="die Katze",
            word="Katze",
            pos_tag="NN",
            part_of_speech=PartOfSpeech.Noun,
            translated_en=word_translated_stub,
            translated_ru=word_translated_stub,
            noun_properties=GermanNounProperties(
                singular_form="Katze", plural_form="Katzen", genus=GermanNounGenus.Feminine
            ),
            sentence_example=sentence_example_stub_text,
            sentence_example_translated_en=word_translated_stub,
        )
        assert expected == self.extract_word_data("die Katze")

    def test_noun_in_plural_given(self) -> None:
        expected = GermanWordData(
            raw_word="Märkte",
            word="Märkte",
            pos_tag="NN",
            part_of_speech=PartOfSpeech.Noun,
            translated_en=word_translated_stub,
            translated_ru=word_translated_stub,
            noun_properties=GermanNounProperties(
                singular_form="Markt", plural_form="Märkte", genus=GermanNounGenus.Masculine
            ),
            sentence_example=sentence_example_stub_text,
            sentence_example_translated_en=word_translated_stub,
        )
        assert expected == self.extract_word_data("Märkte")

    def test_adjective_conjugated_given(self) -> None:
        expected = GermanWordData(
            raw_word="schnelle",
            word="schnelle",
            pos_tag="ADJ(A)",
            part_of_speech=PartOfSpeech.Other,
            translated_en=word_translated_stub,
            translated_ru=word_translated_stub,
            noun_properties=None,
            sentence_example=sentence_example_stub_text,
            sentence_example_translated_en=word_translated_stub,
        )
        assert expected == self.extract_word_data("schnelle")

    def test_noun_with_mistake_given(self) -> None:
        actual = self.extract_word_data("Erfarung")
        assert actual.raw_word == "Erfarung"
        assert actual.word == "Erfahrung"
        assert actual.part_of_speech == PartOfSpeech.Noun

    def test_verb_with_mistake_given(self) -> None:
        actual = self.extract_word_data("empfelen")
        assert actual.word == "empfehlen"
        assert actual.part_of_speech == PartOfSpeech.Verb

    def test_noun_with_mistake_and_not_best_correction(self) -> None:
        actual = self.extract_word_data("Hönig")
        assert actual.word == "König"  # But Honig would be better
        assert actual.part_of_speech == PartOfSpeech.Noun

    def test_reflexive_verb(self) -> None:
        expected = GermanWordData(
            raw_word="sich interessieren",
            word="sich interessieren",
            pos_tag="VV(INF)",
            part_of_speech=PartOfSpeech.Verb,
            translated_en="to " + word_translated_stub,
            translated_ru=word_translated_stub,
            noun_properties=None,
            sentence_example=sentence_example_stub_text,
            sentence_example_translated_en=word_translated_stub,
        )
        assert expected == self.extract_word_data("sich interessieren")

    def test_reflexive_verb_2(self) -> None:
        actual = self.extract_word_data("sich vorstellen")
        assert actual.pos_tag == "VV(INF)"
        assert actual.part_of_speech == PartOfSpeech.Verb
        assert actual.word == "sich vorstellen"

    def test_rare_adjective(self) -> None:
        # Identified as FM = Fremdsprachliches Material
        expected = GermanWordData(
            raw_word="perplex",
            word="perplex",
            pos_tag="FM",
            part_of_speech=PartOfSpeech.Other,
            translated_en=word_translated_stub,
            translated_ru=word_translated_stub,
            noun_properties=None,
            sentence_example=sentence_example_stub_text,
            sentence_example_translated_en=word_translated_stub,
        )
        assert expected == self.extract_word_data("perplex")

    def test_adjective_detected_as_noun_not_found_in_dict(self) -> None:
        expected = GermanWordData(
            raw_word="zwanglos",
            word="zwanglos",
            pos_tag="ADJ(D)",
            part_of_speech=PartOfSpeech.Other,
            translated_en=word_translated_stub,
            translated_ru=word_translated_stub,
            noun_properties=None,
            sentence_example=sentence_example_stub_text,
            sentence_example_translated_en=word_translated_stub,
        )
        assert expected == self.extract_word_data("zwanglos")

    def test_verb_false_positively_detected_as_adjective(self) -> None:
        actual = self.extract_word_data("lauten")
        assert actual.pos_tag == "ADJ(A)"
        assert actual.part_of_speech == PartOfSpeech.Other
        assert actual.word == "lauten"
        assert actual.noun_properties is None

    def test_adjective_not_false_positively_detected_as_verb(self) -> None:
        actual = self.extract_word_data("bewusst")
        assert actual.pos_tag == "ADJ(D)"
        assert actual.part_of_speech == PartOfSpeech.Other
        assert actual.word == "bewusst"
        assert actual.noun_properties is None

    def test_adjective_also_perfekt_verb_form_ambiguity(self) -> None:
        actual = self.extract_word_data("angetrunken")
        # Wrong POS, but at least it's not autocorrected to "antrinken"
        assert actual.pos_tag == "VV(PP)"
        assert actual.part_of_speech == PartOfSpeech.Verb
        assert actual.word == "angetrunken"
        assert actual.noun_properties is None

    def test_verb_with_grammatical_case_note(self) -> None:
        actual = self.extract_word_data("anrufen (+Akk)")
        assert actual.raw_word == "anrufen (+Akk)"
        assert actual.pos_tag == "VV(INF)"
        assert actual.part_of_speech == PartOfSpeech.Verb
        assert actual.word == "anrufen"
        assert actual.word_note_suffix == "(+ Akk.)"
        assert actual.noun_properties is None

    def test_adjective_not_auto_corrected_to_verb(self) -> None:
        actual = self.extract_word_data("versetzt")
        assert actual.word == "versetzt"

    def extract_word_data(self, word: str) -> GermanWordData:
        word_data = self.do_post_and_parse(
            "/api/generateWordData",
            {"word": word, "language": "de"},
            GermanWordData,
        )
        assert word_data.sentence_example == sentence_example_stub_text
        assert word_data.sentence_example_translated_en == word_translated_stub
        return word_data
