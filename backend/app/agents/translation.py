"""Translation Agent — renders the final answer in the target Indian language."""
from __future__ import annotations

from loguru import logger

from ..graph.state import GraphState
from ..languages import language_name
from ..llm.providers import LLMError
from .base import Agent, AgentResult


class TranslationAgent(Agent):
    name = "translation"
    role = "Translation Agent"
    persona = (
        "You are an expert educational translator. Translate content into the target "
        "language while preserving technical terms, Markdown structure and meaning. "
        "Return ONLY the translated text."
    )

    def run(self, state: GraphState) -> AgentResult:
        target = state.language
        if target == "en" or not state.answer:
            state.final_response = state.answer
            state.log(self.name, "no translation needed (English)")
            return AgentResult(self.name, "skipped")

        prompt = (
            f"Translate the following educational content into "
            f"{language_name(target)} ({target}). Keep Markdown and technical terms.\n\n"
            f"{state.answer}"
        )
        # If translation fails (e.g. provider rate-limited), fall back to the
        # original answer rather than losing the whole response.
        try:
            translated = self.think(prompt, max_tokens=1200)
        except LLMError as exc:
            logger.warning(f"Translation skipped ({exc}); returning original answer")
            state.final_response = state.answer
            state.log(self.name, f"translation unavailable ({language_name(target)})")
            return AgentResult(self.name, "translation-skipped")
        state.final_response = translated
        state.log(self.name, f"translated to {language_name(target)}")
        return AgentResult(self.name, translated)
