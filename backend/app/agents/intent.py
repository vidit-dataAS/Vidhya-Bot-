"""Intent Detection Agent — classifies the user's request and routing needs."""
from __future__ import annotations

import json

from ..graph.state import GraphState
from .base import Agent, AgentResult

_VALID = {"explain", "notes", "quiz", "assessment", "curriculum", "research"}


class IntentAgent(Agent):
    name = "intent"
    role = "Intent Detection Agent"
    persona = (
        "You are an intent classifier for an AI tutor. Given a user message, "
        "respond ONLY with compact JSON: {\"intent\": one of "
        "[explain, notes, quiz, assessment, curriculum, research], "
        "\"needs_research\": true|false}. No prose."
    )

    def run(self, state: GraphState) -> AgentResult:
        raw = self.think(state.query, max_tokens=120)
        intent, needs_research = "explain", False
        try:
            parsed = json.loads(_extract_json(raw))
            intent = parsed.get("intent", "explain")
            needs_research = bool(parsed.get("needs_research", False))
        except Exception:
            pass
        if intent not in _VALID:
            intent = "explain"
        state.intent = intent
        state.needs_research = needs_research
        state.log(self.name, f"intent={intent}, research={needs_research}",
                  intent=intent)
        return AgentResult(self.name, intent, {"intent": intent,
                                               "needs_research": needs_research})


def _extract_json(text: str) -> str:
    start = text.find("{")
    end = text.rfind("}")
    return text[start : end + 1] if start != -1 and end != -1 else "{}"
