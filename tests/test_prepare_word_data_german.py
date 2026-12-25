from typing import Final

import pytest
from base_app_test import AbstractAppRestTest
from stubs.stub_llm_provider import STANDARD_RESPONSE_STUB

import app.german_data_extract
import app.utils
from app.german_data_extract import GermanWordData, PartOfSpeech
from app.word_hints import WordHints

sentence_example_stub_text: Final[str] = STANDARD_RESPONSE_STUB
word_translated_stub: Final[str] = "_"
sentence_example_translated_en_stub_text: Final[str] = word_translated_stub
sentence_example_translated_ru_stub_text: Final[str] = word_translated_stub


@pytest.mark.asyncio(loop_scope="class")
class TestGermanPrepareData(AbstractAppRestTest):
    async def test_empty_string(self):
        with pytest.raises(ValueError):
            await self.prepare_data("")

    async def test_spaces_string(self):
        with pytest.raises(ValueError):
            await self.prepare_data("   ")

    async def test_non_words_symbol(self):
        with pytest.raises(ValueError):
            await self.prepare_data("$")

    async def test_non_words_dot(self):
        with pytest.raises(ValueError):
            await self.prepare_data(".")

    async def test_non_words_comma(self):
        with pytest.raises(ValueError):
            await self.prepare_data(",")

    async def test_non_words_dash(self):
        with pytest.raises(ValueError):
            await self.prepare_data("-")

    async def test_noun_feminine(self):
        expected = GermanWordData(
            raw_word="Katze",
            word="Katze",
            pos_tag="NN",
            part_of_speech=PartOfSpeech.Noun,
            translated_en=word_translated_stub,
            translated_ru=word_translated_stub,
            noun_properties=app.german_data_extract.GermanNounProperties(
                singular_form="Katze", plural_form="Katzen", genus="f"
            ),
            sentence_example=sentence_example_stub_text,
            sentence_example_translated_en=sentence_example_translated_en_stub_text,
        )
        assert expected == await self.prepare_data("Katze")

    async def test_noun_no_plural(self):
        expected = GermanWordData(
            raw_word="Schnee",
            word="Schnee",
            pos_tag="NN",
            part_of_speech=PartOfSpeech.Noun,
            translated_en=word_translated_stub,
            translated_ru=word_translated_stub,
            noun_properties=app.german_data_extract.GermanNounProperties(
                singular_form="Schnee", plural_form="", genus="m"
            ),
            sentence_example=sentence_example_stub_text,
            sentence_example_translated_en=sentence_example_translated_en_stub_text,
        )
        assert expected == await self.prepare_data("Schnee")

    async def test_noun_two_plural(self):
        expected = GermanWordData(
            raw_word="Band",
            word="Band",
            pos_tag="NN",
            part_of_speech=PartOfSpeech.Noun,
            translated_en=word_translated_stub,
            translated_ru=word_translated_stub,
            noun_properties=app.german_data_extract.GermanNounProperties(
                singular_form="Band", plural_form="Bänder", genus="n"
            ),
            sentence_example=sentence_example_stub_text,
            sentence_example_translated_en=sentence_example_translated_en_stub_text,
        )
        assert expected == await self.prepare_data("Band")

    async def test_noun_two_meanings_with_different_genus(self):
        # "Kiefer" can mean both "jaw" and "pine", with masculine and feminine articles respectively.
        actual = await self.prepare_data("Kiefer")

        assert actual.raw_word == "Kiefer"
        assert actual.word == "Kiefer"
        assert actual.noun_properties is not None
        assert actual.noun_properties.genus in {"m", "f"}

    async def test_noun_no_singular(self):
        expected = GermanWordData(
            raw_word="Ferien",
            word="Ferien",
            pos_tag="NN",
            part_of_speech=PartOfSpeech.Noun,
            translated_en=word_translated_stub,
            translated_ru=word_translated_stub,
            noun_properties=app.german_data_extract.GermanNounProperties(
                singular_form="", plural_form="Ferien", genus="pl"
            ),
            sentence_example=sentence_example_stub_text,
            sentence_example_translated_en=sentence_example_translated_en_stub_text,
        )
        assert expected == await self.prepare_data("Ferien")

    async def test_noun_ambiguity_with_verb(self):
        expected = GermanWordData(
            raw_word="Schwimmen",
            word="Schwimmen",
            pos_tag="NNI",
            part_of_speech=PartOfSpeech.Noun,
            translated_en=word_translated_stub,
            translated_ru=word_translated_stub,
            noun_properties=app.german_data_extract.GermanNounProperties(
                singular_form="Schwimmen", plural_form="", genus="n"
            ),
            sentence_example=sentence_example_stub_text,
            sentence_example_translated_en=sentence_example_translated_en_stub_text,
        )
        assert expected == await self.prepare_data("Schwimmen")

    async def test_verb(self):
        expected = GermanWordData(
            raw_word="schlafen",
            word="schlafen",
            pos_tag="VV(INF)",
            part_of_speech=PartOfSpeech.Verb,
            translated_en="to " + word_translated_stub,
            translated_ru=word_translated_stub,
            noun_properties=None,
            sentence_example=sentence_example_stub_text,
            sentence_example_translated_en=sentence_example_translated_en_stub_text,
        )
        assert expected == await self.prepare_data("schlafen")

    async def test_adjective(self):
        expected = GermanWordData(
            raw_word="lustig",
            word="lustig",
            pos_tag="ADJ(D)",
            part_of_speech=PartOfSpeech.Other,
            translated_en=word_translated_stub,
            translated_ru=word_translated_stub,
            noun_properties=None,
            sentence_example=sentence_example_stub_text,
            sentence_example_translated_en=sentence_example_translated_en_stub_text,
        )
        assert expected == await self.prepare_data("lustig")

    async def test_subordinating_conjunction(self):
        expected = GermanWordData(
            raw_word="obgleich",
            word="obgleich",
            pos_tag="KOUS",
            part_of_speech=PartOfSpeech.Other,
            translated_en=word_translated_stub,
            translated_ru=word_translated_stub,
            noun_properties=None,
            sentence_example=sentence_example_stub_text,
            sentence_example_translated_en=sentence_example_translated_en_stub_text,
        )
        assert expected == await self.prepare_data("obgleich")

    async def test_coordinating_conjunction(self):
        expected = GermanWordData(
            raw_word="und",
            word="und",
            pos_tag="KON",
            part_of_speech=PartOfSpeech.Other,
            translated_en=word_translated_stub,
            translated_ru=word_translated_stub,
            noun_properties=None,
            sentence_example=sentence_example_stub_text,
            sentence_example_translated_en=sentence_example_translated_en_stub_text,
        )
        assert expected == await self.prepare_data("und")

    async def test_adverb(self):
        expected = GermanWordData(
            raw_word="gerade",
            word="gerade",
            pos_tag="ADV",
            part_of_speech=PartOfSpeech.Other,
            translated_en=word_translated_stub,
            translated_ru=word_translated_stub,
            noun_properties=None,
            sentence_example=sentence_example_stub_text,
            sentence_example_translated_en=sentence_example_translated_en_stub_text,
        )
        assert expected == await self.prepare_data("gerade")

    async def test_with_hint(self):
        expected = GermanWordData(
            raw_word="lustig",
            word="lustig",
            pos_tag="ADJ(D)",
            part_of_speech=PartOfSpeech.Other,
            translated_en=word_translated_stub,
            translated_ru="смешной, весёлый",
            noun_properties=None,
            sentence_example=sentence_example_stub_text,
            sentence_example_translated_en=sentence_example_translated_en_stub_text,
        )
        with self.get_test_context():
            assert expected == await app.german_data_extract.prepare_data_for_german_word(
                "lustig",
                hints=WordHints("смешной, весёлый"),
            )

    async def test_preposition(self):
        expected = GermanWordData(
            raw_word="durch",
            word="durch",
            pos_tag="APPR",
            part_of_speech=PartOfSpeech.Other,
            translated_en=word_translated_stub,
            translated_ru=word_translated_stub,
            noun_properties=None,
            sentence_example=sentence_example_stub_text,
            sentence_example_translated_en=sentence_example_translated_en_stub_text,
        )
        assert expected == await self.prepare_data("durch")

    # Other examples: Selbsteinschätzung, Klimmzugstange, Berufseinstieg, Erachten, Achterbahnfahren, Freiklettern, Tiefseetauschen, Eisbaden, Fallschirmspringen.
    async def test_noun_not_found_in_dictionary(self):
        expected = GermanWordData(
            raw_word="Kuddelmuddelkiste",
            word="Kuddelmuddelkiste",
            pos_tag="NN",
            part_of_speech=PartOfSpeech.Noun,
            translated_en=word_translated_stub,
            translated_ru=word_translated_stub,
            noun_properties=None,
            sentence_example=sentence_example_stub_text,
            sentence_example_translated_en=sentence_example_translated_en_stub_text,
        )
        assert expected == await self.prepare_data("Kuddelmuddelkiste")

    async def test_noun_with_article_given(self):
        expected = GermanWordData(
            raw_word="die Katze",
            word="Katze",
            pos_tag="NN",
            part_of_speech=PartOfSpeech.Noun,
            translated_en=word_translated_stub,
            translated_ru=word_translated_stub,
            noun_properties=app.german_data_extract.GermanNounProperties(
                singular_form="Katze", plural_form="Katzen", genus="f"
            ),
            sentence_example=sentence_example_stub_text,
            sentence_example_translated_en=sentence_example_translated_en_stub_text,
        )
        assert expected == await self.prepare_data("die Katze")

    async def test_noun_in_plural_given(self):
        expected = GermanWordData(
            raw_word="Märkte",
            word="Märkte",
            pos_tag="NN",
            part_of_speech=PartOfSpeech.Noun,
            translated_en=word_translated_stub,
            translated_ru=word_translated_stub,
            noun_properties=app.german_data_extract.GermanNounProperties(
                singular_form="Markt", plural_form="Märkte", genus="m"
            ),
            sentence_example=sentence_example_stub_text,
            sentence_example_translated_en=sentence_example_translated_en_stub_text,
        )
        assert expected == await self.prepare_data("Märkte")

    async def test_adjective_conjugated_given(self):
        expected = GermanWordData(
            raw_word="schnelle",
            word="schnelle",
            pos_tag="ADJ(A)",
            part_of_speech=PartOfSpeech.Other,
            translated_en=word_translated_stub,
            translated_ru=word_translated_stub,
            noun_properties=None,
            sentence_example=sentence_example_stub_text,
            sentence_example_translated_en=sentence_example_translated_en_stub_text,
        )
        assert expected == await self.prepare_data("schnelle")

    async def test_noun_with_mistake_given(self):
        actual = await self.prepare_data("Erfarung")
        assert actual.raw_word == "Erfarung"
        assert actual.word == "Erfahrung"
        assert actual.part_of_speech == PartOfSpeech.Noun

    async def test_verb_with_mistake_given(self):
        actual = await self.prepare_data("empfelen")
        assert actual.word == "empfehlen"
        assert actual.part_of_speech == PartOfSpeech.Verb

    async def test_noun_with_mistake_and_not_best_correction(self):
        actual = await self.prepare_data("Hönig")
        assert actual.word == "König"  # But Honig would be better
        assert actual.part_of_speech == PartOfSpeech.Noun

    async def test_reflexive_verb(self):
        expected = GermanWordData(
            raw_word="sich interessieren",
            word="sich interessieren",
            pos_tag="VV(INF)",
            part_of_speech=PartOfSpeech.Verb,
            translated_en="to " + word_translated_stub,
            translated_ru=word_translated_stub,
            noun_properties=None,
            sentence_example=sentence_example_stub_text,
            sentence_example_translated_en=sentence_example_translated_en_stub_text,
        )
        assert expected == await self.prepare_data("sich interessieren")

    async def test_reflexive_verb_2(self):
        actual = await self.prepare_data("sich vorstellen")
        assert actual.pos_tag == "VV(INF)"
        assert actual.part_of_speech == PartOfSpeech.Verb
        assert actual.word == "sich vorstellen"

    async def test_rare_adjective(self):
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
            sentence_example_translated_en=sentence_example_translated_en_stub_text,
        )
        assert expected == await self.prepare_data("perplex")

    async def test_adjective_detected_as_noun_not_found_in_dict(self):
        expected = GermanWordData(
            raw_word="zwanglos",
            word="zwanglos",
            pos_tag="ADJ(D)",
            part_of_speech=PartOfSpeech.Other,
            translated_en=word_translated_stub,
            translated_ru=word_translated_stub,
            noun_properties=None,
            sentence_example=sentence_example_stub_text,
            sentence_example_translated_en=sentence_example_translated_en_stub_text,
        )
        assert expected == await self.prepare_data("zwanglos")

    async def test_verb_false_positively_detected_as_adjective(self):
        actual = await self.prepare_data("lauten")
        assert actual.pos_tag == "ADJ(A)"
        assert actual.part_of_speech == PartOfSpeech.Other
        assert actual.word == "lauten"
        assert actual.noun_properties is None

    async def test_adjective_not_false_positively_detected_as_verb(self):
        actual = await self.prepare_data("bewusst")
        assert actual.pos_tag == "ADJ(D)"
        assert actual.part_of_speech == PartOfSpeech.Other
        assert actual.word == "bewusst"
        assert actual.noun_properties is None

    async def test_adjective_also_perfekt_verb_form_ambiguity(self):
        actual = await self.prepare_data("angetrunken")
        # Wrong POS, but at least it's not autocorrected to "antrinken"
        assert actual.pos_tag == "VV(PP)"
        assert actual.part_of_speech == PartOfSpeech.Verb
        assert actual.word == "angetrunken"
        assert actual.noun_properties is None

    async def test_verb_with_grammatical_case_note(self):
        actual = await self.prepare_data("anrufen (+Akk)")
        assert actual.raw_word == "anrufen (+Akk)"
        assert actual.pos_tag == "VV(INF)"
        assert actual.part_of_speech == PartOfSpeech.Verb
        assert actual.word == "anrufen"
        assert actual.word_note_suffix == "(+ Akk.)"
        assert actual.noun_properties is None

    async def test_adjective_not_auto_corrected_to_verb(self):
        actual = await self.prepare_data("versetzt")
        assert actual.word == "versetzt"

    async def prepare_data(self, word: str) -> app.german_data_extract.GermanWordData:
        with self.get_test_context():
            return await app.german_data_extract.prepare_data_for_german_word(word, hints=WordHints(""))
