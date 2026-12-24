import pytest
from base_app_test import AbstractAppRestTest

from app.german_data_extract import (
    GermanWordData,
    PartOfSpeech,
    prepare_data_for_german_word,
)
from app.word_hints import WordHints


@pytest.mark.asyncio(loop_scope="class")
class TestGermanPhrasePrepareData(AbstractAppRestTest):
    @pytest.mark.asyncio(loop_scope="class")
    async def test_abbreviations_expanded_for_llm_and_translation_but_compacted_in_data(self, monkeypatch):
        llm_input: list[str] = []
        translation_inputs: list[str] = []

        async def generate_sentence_example(word: str, language: str, is_phrase: bool) -> str:
            llm_input.append(word)
            assert language == "German"
            assert is_phrase
            return "Jemandem wurde geholfen."

        async def translate_to_en(text: str, part_of_speech: PartOfSpeech) -> str:
            translation_inputs.append(text)
            return "translated"

        async def translate_to_ru(text: str, hints: WordHints) -> str:
            translation_inputs.append(text)
            return "перевод"

        monkeypatch.setattr("app.german_data_extract.generate_sentence_example_with_llm", generate_sentence_example)
        monkeypatch.setattr("app.german_data_extract.translate_de_to_en", translate_to_en)
        monkeypatch.setattr("app.german_data_extract.translate_de_to_ru", translate_to_ru)

        with self.get_test_context():
            actual = await prepare_data_for_german_word("jdm etw geben", hints=WordHints(""))

        assert llm_input == ["jemandem etwas geben"]
        assert translation_inputs == ["jemandem etwas geben", "jemandem etwas geben"]
        assert actual.word == "jdm etw geben"
        assert actual.sentence_example == "Jemandem wurde geholfen."

    async def test_collocation(self):
        actual = await self.prepare_data("eine Entscheidung treffen")
        assert actual.pos_tag == ""
        assert actual.part_of_speech == PartOfSpeech.Other
        assert actual.raw_word == "eine Entscheidung treffen"
        assert actual.word == "eine Entscheidung treffen"
        assert actual.word_note_suffix == ""
        assert actual.noun_properties is None

    async def test_phrase_with_grammatical_case_note(self):
        actual = await self.prepare_data("Angst haben vor (+Dat)")
        assert actual.pos_tag == ""
        assert actual.part_of_speech == PartOfSpeech.Other
        assert actual.raw_word == "Angst haben vor (+Dat)"
        assert actual.word == "Angst haben vor"
        assert actual.word_note_suffix == "(+ Dat.)"
        assert actual.noun_properties is None

    async def test_case_note_is_excluded_from_llm_and_translations(self, monkeypatch):
        llm_input: list[str] = []
        translation_inputs: list[str] = []

        async def generate_sentence_example(word: str, language: str, is_phrase: bool) -> str:
            llm_input.append(word)
            assert language == "German"
            assert is_phrase
            return "Sie hat Angst vor dem Hund."

        async def translate_to_en(text: str, part_of_speech: PartOfSpeech) -> str:
            translation_inputs.append(text)
            return "translated"

        async def translate_to_ru(text: str, hints: WordHints) -> str:
            translation_inputs.append(text)
            return "перевод"

        monkeypatch.setattr("app.german_data_extract.generate_sentence_example_with_llm", generate_sentence_example)
        monkeypatch.setattr("app.german_data_extract.translate_de_to_en", translate_to_en)
        monkeypatch.setattr("app.german_data_extract.translate_de_to_ru", translate_to_ru)

        with self.get_test_context():
            actual = await prepare_data_for_german_word("Angst haben vor +Dat.", hints=WordHints(""))

        assert llm_input == ["Angst haben vor"]
        assert translation_inputs == ["Angst haben vor", "Angst haben vor"]
        assert actual.word_note_suffix == "(+ Dat.)"

    async def test_phrase_with_mistake_given_not_corrected(self):
        actual = await self.prepare_data("Entsheidung treffen")
        assert actual.raw_word == "Entsheidung treffen"
        assert actual.word == "Entsheidung treffen"

    async def prepare_data(self, phrase: str) -> GermanWordData:
        with self.get_test_context():
            return await prepare_data_for_german_word(phrase, hints=WordHints(""))
