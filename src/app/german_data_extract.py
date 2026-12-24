import logging
import re
from enum import Enum

from HanTa.HanoverTagger import HanoverTagger
from pydantic import BaseModel

from app.common_data_extract import generate_sentence_example_with_llm
from app.german_noun_properties import GermanNounProperties
from app.german_noun_properties_extractor import GermanNounPropertiesExtractor
from app.german_noun_properties_extractor_fallback import FallbackGermanNounPropertiesExtractor
from app.german_noun_properties_extractor_german_nouns import GermanNounsNounPropertiesExtractor
from app.german_noun_properties_extractor_wiktapi import WiktApiGermanNounPropertiesExtractor
from app.spelling import correct_spelling
from app.translate import translate_text
from app.utils import check
from app.word_hints import WordHints

_GERMAN_CASE_ABBREVIATIONS = {"jdm": "jemandem", "jdn": "jemanden", "etw": "etwas"}
_GERMAN_CASE_ABBREVIATION_PATTERN = re.compile(
    r"\b(jdm|jdn|etw)\b\.?",
    re.IGNORECASE,
)
_GERMAN_CASE_NOTE_PATTERN = re.compile(
    r"\s*(?:\(\s*\+\s*(?P<parenthesized>Akk|Dat|Gen)\.?\s*\)|\+\s*(?P<unparenthesized>Akk|Dat|Gen)\.?)\s*$"
)

_pos_tagger_de = HanoverTagger("morphmodel_ger.pgz")
_noun_properties_extractor: GermanNounPropertiesExtractor = FallbackGermanNounPropertiesExtractor(
    WiktApiGermanNounPropertiesExtractor(),
    GermanNounsNounPropertiesExtractor(),
)


class PartOfSpeech(Enum):
    Noun = "noun"
    Verb = "verb"
    Other = "other"


def pos_tag_to_part_of_speech(pos_tag: str) -> PartOfSpeech:
    if pos_tag in {"NN", "NNI", "NE"}:
        return PartOfSpeech.Noun
    if pos_tag.startswith("VV"):
        return PartOfSpeech.Verb
    return PartOfSpeech.Other


def post_process_en_translation(translated_text: str, part_of_speech: PartOfSpeech) -> str:
    if part_of_speech == PartOfSpeech.Verb:
        if not translated_text.startswith("to "):
            return "to " + translated_text
    elif part_of_speech == PartOfSpeech.Noun and translated_text.startswith("the "):
        return translated_text[4:]
    return translated_text


class GermanWordData(BaseModel):
    # Word as entered by the user, before any processing (stripping article and note suffix, spell check).
    raw_word: str
    # Processed word. Doesn't contain noun article, note suffixes (like '(+Dat)').
    # But does contain "sich" in the case of reflexive verbs if it was specified in the original word.
    word: str
    pos_tag: str
    part_of_speech: PartOfSpeech
    translated_en: str
    translated_ru: str
    noun_properties: GermanNounProperties | None
    sentence_example: str
    sentence_example_translated_en: str
    # All that shouldn't be translated or said by TTS, but should be in the card. For example, grammatical case
    word_note_suffix: str = ""


def strip_noun_article(word: str) -> str:
    if word.startswith("der ") or word.startswith("die ") or word.startswith("das "):
        return word[4:]
    return word


def extract_note_suffix(word_infinitive: str) -> tuple[str, str]:
    match = _GERMAN_CASE_NOTE_PATTERN.search(word_infinitive)
    if match:
        case = match.group("parenthesized") or match.group("unparenthesized")
        return word_infinitive[: match.start()].strip(), f"(+ {case}.)"

    return word_infinitive, ""


def expand_german_case_abbreviations(text: str) -> str:
    def replace(match: re.Match[str]) -> str:
        abbreviation = match.group(1).lower()
        replacement = _GERMAN_CASE_ABBREVIATIONS[abbreviation]
        if match.group(1)[0].isupper():
            return replacement.capitalize()
        return replacement

    return _GERMAN_CASE_ABBREVIATION_PATTERN.sub(replace, text)


async def prepare_data_for_german_word(original_word_or_phrase: str, hints: WordHints) -> GermanWordData:
    word_or_phrase = strip_noun_article(original_word_or_phrase)
    check(len(word_or_phrase.strip()) > 0, "Expected non empty word_or_phrase")

    if not is_single_word(word_or_phrase):
        return await prepare_data_for_german_phrase(original_word_or_phrase, word_or_phrase, hints)

    word = word_or_phrase
    word, word_note_suffix = extract_note_suffix(word)
    before_correcting_word = word
    word = correct_spelling(word, language="de")
    if before_correcting_word != word:
        logging.info(f"Corrected spelling from {before_correcting_word} to {word}")

    _, pos_tag = get_part_of_speech(word)
    part_of_speech = detect_part_of_speech_for_single_word(word, pos_tag)

    noun_properties = None
    word_infinitive_for_card = word
    word_with_article = word

    if part_of_speech == PartOfSpeech.Noun:
        noun_properties = await _noun_properties_extractor.extract(word)
        word_with_article = f"{noun_properties.article} {word}" if noun_properties else word

    german_sentence_example = await generate_sentence_example_with_llm(
        word_with_article, language="German", is_phrase=False
    )
    sentence_example_translated_en = await translate_text(german_sentence_example, src="de", dest="en")

    return GermanWordData(
        raw_word=original_word_or_phrase,
        word=word_infinitive_for_card,
        pos_tag=pos_tag,
        part_of_speech=part_of_speech,
        word_note_suffix=word_note_suffix,
        translated_en=await translate_de_to_en(word_with_article, part_of_speech),
        translated_ru=await translate_de_to_ru(word_with_article, hints),
        noun_properties=noun_properties,
        sentence_example=german_sentence_example,
        sentence_example_translated_en=sentence_example_translated_en,
    )


def get_part_of_speech(word: str) -> tuple[str, str]:
    return _pos_tagger_de.analyze(strip_sich_from_reflexive_verb(word))


def strip_sich_from_reflexive_verb(word: str) -> str:
    if is_reflexive_verb(word):
        return word[5:]
    return word


def is_reflexive_verb(word: str) -> bool:
    return word.startswith("sich ")


def detect_part_of_speech_for_single_word(word: str, pos_tag: str) -> PartOfSpeech:
    check(pos_tag not in ["XY", "$,", "$.", "$("], f"Non word: {word}, pos_tag={pos_tag}")
    part_of_speech = pos_tag_to_part_of_speech(pos_tag)

    if part_of_speech == PartOfSpeech.Noun and word[0].islower():
        logging.warning(
            f"Word {word} sparts with small letter, but was detected by POS tagger as noun, pos_tag={pos_tag}"
        )
        return PartOfSpeech.Other

    if is_reflexive_verb(word) and part_of_speech != PartOfSpeech.Verb:
        logging.warning(f"Word {word} is reflexive verb, but was detected by POS tagger as {part_of_speech.value}")
        return PartOfSpeech.Verb

    return part_of_speech


async def prepare_data_for_german_phrase(raw_word: str, phrase: str, hints: WordHints) -> GermanWordData:
    phrase, note_suffix = extract_note_suffix(phrase)
    expanded_phrase = expand_german_case_abbreviations(phrase)
    german_sentence_example = await generate_sentence_example_with_llm(
        expanded_phrase, language="German", is_phrase=True
    )

    return GermanWordData(
        raw_word=raw_word,
        word=phrase,
        pos_tag="",
        part_of_speech=PartOfSpeech.Other,
        translated_en=await translate_de_to_en(expanded_phrase, PartOfSpeech.Other),
        translated_ru=await translate_de_to_ru(expanded_phrase, hints),
        noun_properties=None,
        sentence_example=german_sentence_example,
        sentence_example_translated_en=await translate_text(german_sentence_example, src="de", dest="en"),
        word_note_suffix=note_suffix,
    )


async def translate_de_to_ru(text: str, hints: WordHints) -> str:
    if hints.translated_ru:
        return hints.translated_ru
    else:
        return (await translate_text(text, src="de", dest="ru")).lower()


async def translate_de_to_en(text: str, part_of_speech: PartOfSpeech) -> str:
    translation = (await translate_text(text, src="de", dest="en")).lower()
    return post_process_en_translation(translation, part_of_speech)


def is_single_word(word_or_phrase: str) -> bool:
    word_or_phrase = strip_sich_from_reflexive_verb(word_or_phrase)
    word_or_phrase, _ = extract_note_suffix(word_or_phrase)
    return " " not in word_or_phrase
