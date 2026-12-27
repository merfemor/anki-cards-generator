from pathlib import Path
from typing import Final

from app.tts import TextToSpeechEngine

STUB_AUDIO_CONTENT: Final[bytes] = b"fake audio"


class StubTextToSpeechEngine(TextToSpeechEngine):
    def text_to_speech_into_file(self, text: str, save_to_path: str, lang: str) -> None:
        Path(save_to_path).write_bytes(STUB_AUDIO_CONTENT)
