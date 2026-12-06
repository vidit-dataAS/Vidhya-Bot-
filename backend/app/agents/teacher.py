"""Teacher Agent — explains concepts, adapted to role and level."""
from __future__ import annotations

from ..graph.state import GraphState
from .base import Agent, AgentResult

# Strong, prescriptive level profiles. Each drives vocabulary, depth, structure
# AND target length, so beginner / intermediate / advanced produce visibly
# different answers rather than three near-identical explanations.
_LEVEL_PROFILE = {
    "beginner": {
        "hint": (
            "AUDIENCE: a complete beginner with no prior knowledge. "
            "Use only plain, everyday words and short sentences. Avoid jargon; "
            "if you must use a technical term, immediately define it in brackets. "
            "Lead with a simple real-life analogy. Keep it short and encouraging. "
            "Do NOT include formulas, proofs, or edge cases."
        ),
        "shape": "## In simple terms\n## A real-life analogy\n## Key points (3-4 short bullets)\n## Quick example",
        "max_tokens": 550,
    },
    "intermediate": {
        "hint": (
            "AUDIENCE: a learner who knows the basics. Assume familiarity with "
            "foundational ideas. Use correct terminology (briefly defined the "
            "first time). Include a worked example and explain the 'why', not "
            "just the 'what'. Moderate depth."
        ),
        "shape": "## Overview\n## How it works\n## Worked example\n## Common pitfalls",
        "max_tokens": 850,
    },
    "advanced": {
        "hint": (
            "AUDIENCE: an advanced learner or practitioner. Be precise, rigorous "
            "and technical. Assume expertise — do not re-explain basics. Include "
            "formal definitions, relevant formulas/derivations, edge cases, "
            "trade-offs, and nuances. Reference deeper mechanisms and where the "
            "simple model breaks down."
        ),
        "shape": "## Precise definition\n## Underlying mechanism / derivation\n## Edge cases & nuances\n## Advanced example or application",
        "max_tokens": 1100,
    },
}

_ROLE_HINT = {
    "student": "Teach patiently with worked examples.",
    "teacher": "Frame it so they can re-teach it; add teaching tips.",
    "researcher": "Emphasise depth, citations, and open questions.",
    "professional": "Be practical and application-focused.",
}


class TeacherAgent(Agent):
    name = "teacher"
    role = "Teacher Agent"
    persona = "You are an expert, encouraging tutor who explains clearly and accurately."

    def run(self, state: GraphState) -> AgentResult:
        profile = _LEVEL_PROFILE.get(state.level, _LEVEL_PROFILE["intermediate"])
        role = _ROLE_HINT.get(state.role, "")
        context = ""
        if state.rag_context:
            context += f"\n\nKnowledge base context:\n{state.rag_context}"
        if state.research_notes:
            context += f"\n\nResearch notes:\n{state.research_notes}"

        prompt = (
            f"You are teaching a {state.level}-level {state.role}. Adapt the depth, "
            f"vocabulary and length of your answer to this exact level — a beginner, "
            f"intermediate and advanced answer to the same question must look clearly "
            f"different.\n\n"
            f"{profile['hint']}\n"
            f"Role guidance: {role}\n\n"
            f"Question: {state.query}{context}\n\n"
            f"Structure your Markdown answer with these sections:\n{profile['shape']}\n\n"
            f"Only use the context if it is relevant; do not invent facts."
        )
        answer = self.think(prompt, max_tokens=profile["max_tokens"])
        state.answer = answer
        state.log(self.name, answer)
        return AgentResult(self.name, answer)
