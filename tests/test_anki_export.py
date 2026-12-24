import os
import tempfile

from base_app_test import AbstractAppRestTest

from app import german_anki_generate
from app.german_data_extract import GermanNounProperties, GermanWordData, PartOfSpeech


class TestWordDataExportToAnki(AbstractAppRestTest):
    def test_phrase_audio_expands_abbreviations_without_changing_generated_sentence_audio(self, monkeypatch):
        word_data = GermanWordData(
            raw_word="jdm etw geben",
            word="jdm etw geben",
            pos_tag="",
            part_of_speech=PartOfSpeech.Other,
            translated_en="give something to someone",
            translated_ru="дать кому-то что-то",
            noun_properties=None,
            sentence_example="Er gibt jdm etwas.",
            sentence_example_translated_en="He gives someone something.",
            word_note_suffix="(+ Akk.)",
        )
        audio_texts: list[str] = []
        monkeypatch.setattr(german_anki_generate, "GENERATE_AUDIO_FOR_SENTENCES", True)
        monkeypatch.setattr(
            german_anki_generate,
            "text_to_speech_into_file",
            lambda text, save_to_path, lang: audio_texts.append(text),
        )

        with tempfile.TemporaryDirectory() as temp_dir:
            note = german_anki_generate._create_anki_note_for_german_word_data(
                word_data, german_anki_generate._get_anki_card_model(), [], temp_dir
            )

        assert audio_texts == ["Er gibt jdm etwas.", "jemandem etwas geben"]
        assert note.fields[0] == "jdm etw geben (+ Akk.)"

    def test_export_singe_de_word(self):
        katze_word_data = GermanWordData(
            raw_word="die Katze",
            word="die Katze",
            pos_tag="NN",
            part_of_speech=PartOfSpeech.Noun,
            translated_en="cat",
            translated_ru="кошка",
            noun_properties=GermanNounProperties(
                singular_form="Katze",
                plural_form="Katzen",
                genus="f",
            ),
            sentence_example="Satz Beispiel",
            sentence_example_translated_en="sentence example",
            word_note_suffix="",
        )
        word_data = [katze_word_data]

        with tempfile.NamedTemporaryFile(suffix=".apkg") as tmp_file:
            file_path = tmp_file.name
            assert os.path.getsize(file_path) == 0
            self.run_export(word_data, file_path)
            assert os.path.getsize(file_path) > 0

    def run_export(self, word_data, file_path: str) -> None:
        with self.get_test_context():
            german_anki_generate.export_results_to_anki_deck(word_data, file_path)
