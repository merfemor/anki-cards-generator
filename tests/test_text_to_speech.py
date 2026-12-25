import os
import tempfile

import pytest
from base_app_test import AbstractAppRestTest
from stubs.stub_tts_engine import STUB_AUDIO_CONTENT

from app import tts

pytestmark = pytest.mark.timeout(300)


class TestTextToSpeech(AbstractAppRestTest):
    def run_test(self, word: str, lang: str) -> None:
        with self.get_test_context(), tempfile.TemporaryDirectory() as tmp_dir:
            file_path = os.path.join(tmp_dir, "tts_test_file.mp3")
            tts.text_to_speech_into_file(word, file_path, lang=lang)
            assert os.path.exists(file_path)
            with open(file_path, "rb") as audio_file:
                assert audio_file.read() == STUB_AUDIO_CONTENT

    def test_tts_works_for_german(self):
        self.run_test("die Katze", lang="de")

    def test_tts_works_for_english(self):
        self.run_test("cat", lang="en")
