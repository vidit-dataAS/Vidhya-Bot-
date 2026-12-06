"""Concrete LLM providers: ollama, openai-compatible (OpenAI/Groq), huggingface.

Every provider makes real inference calls. There is no mock or demo provider:
a misconfigured provider raises `LLMError` with a clear message instead of
returning fabricated output.
"""
from __future__ import annotations

import json
import time
from typing import List, Optional

import httpx
from loguru import logger

from ..config import settings
from .base import LLM, Message


class LLMError(RuntimeError):
    """Raised when a provider call fails after retries, with a clean message."""


# ---------------------------------------------------------------------------
# Ollama — local, free, no key. https://ollama.com
# ---------------------------------------------------------------------------
class OllamaLLM(LLM):
    name = "ollama"

    def complete(self, messages, *, temperature=None, max_tokens=None) -> str:
        options = {
            "temperature": temperature if temperature is not None else settings.llm_temperature,
        }
        # Bound generation length. Without num_predict, Ollama generates until EOS
        # (effectively unlimited), which made every agent call far slower than the
        # max_tokens it asked for. This is the single biggest summarise speedup.
        n_predict = max_tokens if max_tokens is not None else settings.llm_max_tokens
        if n_predict:
            options["num_predict"] = int(n_predict)
        if settings.ollama_num_ctx:
            options["num_ctx"] = int(settings.ollama_num_ctx)
        payload = {
            "model": settings.llm_model,
            "messages": [{"role": m.role, "content": m.content} for m in messages],
            "stream": False,
            # Keep the model resident so it is not reloaded between calls.
            "keep_alive": settings.ollama_keep_alive,
            "options": options,
        }
        with httpx.Client(timeout=120) as client:
            r = client.post(f"{settings.ollama_base_url}/api/chat", json=payload)
            r.raise_for_status()
            return r.json()["message"]["content"]


# ---------------------------------------------------------------------------
# OpenAI-compatible (OpenAI, Groq, Together, vLLM, LM Studio, ...).
# Parameterised so any OpenAI-compatible endpoint can reuse it.
# ---------------------------------------------------------------------------
class OpenAILLM(LLM):
    name = "openai"

    def __init__(self, api_key: str | None = None, base_url: str | None = None,
                 model: str | None = None):
        self.api_key = api_key if api_key is not None else settings.openai_api_key
        self.base_url = (base_url or settings.openai_base_url).rstrip("/")
        self.model = model or settings.llm_model

    # Retry transient failures (rate limits / server errors). The free Groq tier
    # in particular returns 429 when several agents fire in quick succession for
    # one chat request — a short backoff almost always clears it.
    _MAX_RETRIES = 3

    def complete(self, messages, *, temperature=None, max_tokens=None) -> str:
        headers = {"Authorization": f"Bearer {self.api_key}"}
        payload = {
            "model": self.model,
            "messages": [{"role": m.role, "content": m.content} for m in messages],
            "temperature": temperature if temperature is not None else settings.llm_temperature,
            "max_tokens": max_tokens or settings.llm_max_tokens,
        }

        last_exc: Exception | None = None
        for attempt in range(1, self._MAX_RETRIES + 1):
            try:
                with httpx.Client(timeout=120) as client:
                    r = client.post(
                        f"{self.base_url}/chat/completions", json=payload, headers=headers
                    )
                # Retry on rate-limit (429) and server errors (5xx).
                if r.status_code == 429 or r.status_code >= 500:
                    # A *daily* token limit (retry-after in minutes) won't clear by
                    # retrying a few seconds later — fail fast with a clear message
                    # instead of burning ~45s on futile retries.
                    if r.status_code == 429 and self._is_daily_limit(r):
                        raise LLMError(self._describe(r))
                    wait = self._retry_after(r, attempt)
                    logger.warning(
                        f"[{self.name}] {r.status_code} from provider "
                        f"(attempt {attempt}/{self._MAX_RETRIES}); retrying in {wait:.1f}s"
                    )
                    last_exc = LLMError(self._describe(r))
                    time.sleep(wait)
                    continue
                r.raise_for_status()
                return r.json()["choices"][0]["message"]["content"]
            except (httpx.TransportError, httpx.TimeoutException) as exc:
                last_exc = exc
                wait = min(2 ** attempt, 8)
                logger.warning(
                    f"[{self.name}] network error ({exc}); "
                    f"retrying in {wait}s (attempt {attempt}/{self._MAX_RETRIES})"
                )
                time.sleep(wait)
            except httpx.HTTPStatusError as exc:
                # Non-retryable (e.g. 401 bad key, 400 bad model) — fail clearly.
                raise LLMError(self._describe(exc.response)) from exc

        raise LLMError(
            f"{self.name} provider failed after {self._MAX_RETRIES} attempts: {last_exc}"
        )

    @staticmethod
    def _is_daily_limit(resp: httpx.Response) -> bool:
        """True when the 429 is a per-day quota (not a short burst limit)."""
        try:
            body = resp.text.lower()
        except Exception:
            body = ""
        if "per day" in body or "tpd" in body or "requests per day" in body:
            return True
        ra = resp.headers.get("retry-after")
        if ra:
            try:
                return float(ra) > 60  # more than a minute -> effectively daily
            except ValueError:
                pass
        return False

    @staticmethod
    def _retry_after(resp: httpx.Response, attempt: int) -> float:
        """Honour the provider's Retry-After header, else exponential backoff."""
        ra = resp.headers.get("retry-after")
        if ra:
            try:
                return min(float(ra), 6.0)
            except ValueError:
                pass
        return min(2 ** attempt, 6)

    def _describe(self, resp: httpx.Response) -> str:
        """Turn a failed HTTP response into a human-readable error."""
        detail = ""
        try:
            body = resp.json()
            detail = body.get("error", {}).get("message") or json.dumps(body)
        except Exception:
            detail = (resp.text or "")[:300]
        if resp.status_code == 401:
            return f"{self.name}: authentication failed (check API key in backend/.env). {detail}"
        if resp.status_code == 429:
            return f"{self.name}: rate limit reached. Please retry in a moment. {detail}"
        if resp.status_code == 400 and "model" in detail.lower():
            return f"{self.name}: model '{self.model}' rejected — it may be deprecated. {detail}"
        return f"{self.name}: request failed ({resp.status_code}). {detail}"


# ---------------------------------------------------------------------------
# Groq — ultra-fast OpenAI-compatible inference (Llama 3, Mixtral, Gemma...).
# Free tier, no GPU needed. https://console.groq.com
# ---------------------------------------------------------------------------
class GroqLLM(OpenAILLM):
    name = "groq"

    def __init__(self):
        super().__init__(
            api_key=settings.groq_api_key,
            base_url=settings.groq_base_url,
            model=settings.llm_model,
        )


# ---------------------------------------------------------------------------
# HuggingFace Transformers (local). Heavy — only used in FULL mode.
# ---------------------------------------------------------------------------
class HuggingFaceLLM(LLM):
    name = "huggingface"
    _pipe = None

    def _ensure(self):
        if self._pipe is None:
            from transformers import pipeline  # type: ignore

            self._pipe = pipeline("text-generation", model=settings.llm_model)
        return self._pipe

    def complete(self, messages, *, temperature=None, max_tokens=None) -> str:
        pipe = self._ensure()
        prompt = "\n".join(f"{m.role}: {m.content}" for m in messages) + "\nassistant:"
        out = pipe(
            prompt,
            max_new_tokens=max_tokens or settings.llm_max_tokens,
            temperature=temperature if temperature is not None else settings.llm_temperature,
            do_sample=True,
        )
        text = out[0]["generated_text"]
        return text.split("assistant:")[-1].strip()
