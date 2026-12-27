from typing import Final

from base.base_endpoint_test import BaseEndpointTest
from stubs.stub_llm_provider import STANDARD_RESPONSE_STUB
from stubs.stub_translator import TRANSLATION_STUB

from app.english_data_extract import EnglishWordData

SENTENCE_EXAMPLE_STUB: Final[str] = STANDARD_RESPONSE_STUB


class TestEnglishPrepareDataEndpoint(BaseEndpointTest):
    def test_empty_word(self):
        assert self.do_post_generate_word_data({"word": "", "language": "en"}).status_code == 400

    def test_spaces(self):
        assert self.do_post_generate_word_data({"word": "     ", "language": "en"}).status_code == 400

    def test_noun(self):
        word_data = self.extract_word_data("cat")
        assert word_data.raw_word == "cat"
        assert word_data.word == "cat"

    def test_verb(self):
        word_data = self.extract_word_data("swim")
        assert word_data.raw_word == "swim"
        assert word_data.word == "swim"

    def test_verb_with_to(self):
        word_data = self.extract_word_data("to swim")
        assert word_data.raw_word == "to swim"
        assert word_data.word == "to swim"

    def test_phrasal_verb(self):
        word_data = self.extract_word_data("cut off")
        assert word_data.raw_word == "cut off"
        assert word_data.word == "cut off"

    def test_phrasal_verb_with_to(self):
        word_data = self.extract_word_data("to cut off")
        assert word_data.raw_word == "to cut off"
        assert word_data.word == "to cut off"

    def test_with_hint(self):
        word_data = self.do_post_and_parse(
            "/api/generateWordData",
            {"word": "miscellaneous", "hints": {"translated_ru": "смешанный, разнообразный"}, "language": "en"},
            EnglishWordData,
        )
        assert word_data.raw_word == "miscellaneous"
        assert word_data.word == "miscellaneous"
        assert word_data.translated_ru == "смешанный, разнообразный"
        assert word_data.sentence_example == SENTENCE_EXAMPLE_STUB
        assert word_data.sentence_example_translated_ru == TRANSLATION_STUB

    def test_word_with_mistake(self):
        word_data = self.extract_word_data("heigh")
        assert word_data.raw_word == "heigh"
        assert word_data.word == "high"

    def test_phrase_with_mistake_not_corrected(self):
        word_data = self.extract_word_data("make and efort")
        assert word_data.raw_word == "make and efort"
        assert word_data.word == "make and efort"

    def extract_word_data(self, word: str) -> EnglishWordData:
        word_data = self.do_post_and_parse("/api/generateWordData", {"word": word, "language": "en"}, EnglishWordData)
        assert word_data.translated_ru == TRANSLATION_STUB
        assert word_data.sentence_example == SENTENCE_EXAMPLE_STUB
        assert word_data.sentence_example_translated_ru == TRANSLATION_STUB
        return word_data
