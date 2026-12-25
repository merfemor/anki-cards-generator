from flask.ctx import RequestContext
from stubs.stub_llm_provider import STANDARD_RESPONSE_STUB, StubLlmProvider
from stubs.stub_translator import TRANSLATION_STUB, StubTranslator
from stubs.stub_tts_engine import StubTextToSpeechEngine

from app.main import create_app


class AbstractAppRestTest:
    def setup_method(self) -> None:
        self.orig_app = create_app(
            StubLlmProvider(STANDARD_RESPONSE_STUB),
            StubTranslator(TRANSLATION_STUB),
            StubTextToSpeechEngine(),
        )
        self.app = self.orig_app.test_client()
        self.orig_app.testing = True

    def get_test_context(self) -> RequestContext:
        return self.orig_app.test_request_context()
