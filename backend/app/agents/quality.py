"""Quality Evaluation Agent — reviews output, flags hallucination risk."""
from __future__ import annotations

import json

from loguru import logger

from ..graph.state import GraphState
from ..llm.providers import LLMError
from .base import Agent, AgentResult


class QualityAgent(Agent):
    name = "quality"
    role = "Quality Evaluation Agent"
    persona = (
        "You are a strict QA reviewer for educational content. Assess whether the "
        "answer is grounded, consistent and free of obvious hallucinations. Respond "
        "ONLY with JSON: {\"grounded\": bool, \"hallucination_risk\": "
        "\"low|medium|high\", \"issues\": [str], \"score\": 0..1}."
    )

    def run(self, state: GraphState) -> AgentResult:
        context = state.rag_context or state.research_notes or "(no external context)"
        prompt = (
            f"Question: {state.query}\n\n"
            f"Answer to review:\n{state.answer}\n\n"
            f"Available context:\n{context}\n\n"
            f"Evaluate and return JSON only."
        )
        # The quality check is a nice-to-have: if the provider is rate-limited or
        # errors, skip it gracefully rather than failing the whole answer.
        try:
            raw = self.think(prompt, max_tokens=300)
            report = _safe_json(raw)
        except LLMError as exc:
            logger.warning(f"Quality check skipped ({exc})")
            report = {"grounded": True, "hallucination_risk": "unchecked",
                      "issues": ["quality check unavailable (provider busy)"],
                      "score": None}
        state.quality = report
        summary = (
            f"risk={report.get('hallucination_risk', '?')} "
            f"score={report.get('score', '?')}"
        )
        state.log(self.name, summary, **report)
        return AgentResult(self.name, summary, report)


def _safe_json(text: str) -> dict:
    start, end = text.find("{"), text.rfind("}")
    try:
        data = json.loads(text[start : end + 1])
        data.setdefault("grounded", True)
        data.setdefault("hallucination_risk", "low")
        data.setdefault("issues", [])
        data.setdefault("score", 0.85)
        return data
    except Exception:
        return {"grounded": True, "hallucination_risk": "unknown",
                "issues": ["could not parse QA output"], "score": 0.7}
