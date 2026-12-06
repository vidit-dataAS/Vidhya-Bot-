"""Content Generation Agent — notes, summaries, flashcards, cheat sheets."""
from __future__ import annotations

from ..graph.state import GraphState
from .base import Agent, AgentResult


class ContentAgent(Agent):
    name = "content"
    role = "Content Generation Agent"
    persona = (
        "You create high-quality study material: structured notes, summaries, "
        "flashcards and revision sheets. Output clean Markdown."
    )

    def run(self, state: GraphState) -> AgentResult:
        context = state.rag_context or state.research_notes
        context_block = ("Context:\n" + context + "\n\n") if context else ""
        prompt = (
            f"Create study material on: {state.query}\n"
            f"Audience: {state.level} {state.role}.\n"
            f"{context_block}"
            f"Produce:\n"
            f"## Notes (concise bullet points)\n"
            f"## Key terms (term — definition)\n"
            f"## Flashcards (Q/A pairs)\n"
            f"## One-line summary"
        )
        material = self.think(prompt, max_tokens=900)
        state.answer = material
        state.log(self.name, material)
        return AgentResult(self.name, material)
