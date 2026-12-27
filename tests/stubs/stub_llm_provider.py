from typing import Final

from app.llm_interact import LlmProvider

STANDARD_RESPONSE_STUB: Final[str] = "This is just some stub sentence example."


class StubLlmProvider(LlmProvider):
    async def ask_llm(self, prompt: str) -> str:
        return STANDARD_RESPONSE_STUB
