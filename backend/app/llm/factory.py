"""LLM factory — selects a real provider from settings.

Online-only: every provider performs live inference. A missing key or unknown
provider raises a clear error immediately — there is no fallback of any kind.
"""
from __future__ import annotations

from functools import lru_cache

from ..config import settings
from .base import LLM
from .providers import GroqLLM, HuggingFaceLLM, OllamaLLM, OpenAILLM


@lru_cache
def get_llm() -> LLM:
    provider = settings.llm_provider.lower()

    if provider == "groq":
        if not settings.groq_api_key:
            raise RuntimeError(
                "LLM_PROVIDER=groq but GROQ_API_KEY is empty. Set it in backend/.env "
                "(get a key at https://console.groq.com/keys)."
            )
        return GroqLLM()

    if provider == "ollama":
        return OllamaLLM()

    if provider == "openai":
        if not settings.openai_api_key:
            raise RuntimeError(
                "LLM_PROVIDER=openai but OPENAI_API_KEY is empty. Set it in backend/.env."
            )
        return OpenAILLM()

    if provider in ("huggingface", "hf"):
        return HuggingFaceLLM()

    raise RuntimeError(
        f"Unknown LLM_PROVIDER '{provider}'. Use one of: groq, ollama, openai, "
        f"huggingface."
    )
