"""Research Agent — gathers external knowledge to ground the answer."""
from __future__ import annotations

from ..graph.state import GraphState
from ..research import web_research
from .base import Agent, AgentResult


class ResearchAgent(Agent):
    name = "research"
    role = "Research Agent"
    persona = (
        "You are a research assistant. Summarise trustworthy, factual information "
        "about the topic in clear bullet points. Cite source types where possible."
    )

    def run(self, state: GraphState) -> AgentResult:
        # 1. Try live web research (Selenium/HTTP) when enabled.
        web_snippets = web_research.search(state.query)
        source_text = "\n".join(s["snippet"] for s in web_snippets)

        prompt = (
            f"Topic: {state.query}\n\n"
            f"Reference material (may be empty):\n{source_text}\n\n"
            f"Write a concise, factual research summary."
        )
        notes = self.think(prompt, max_tokens=500)
        state.research_notes = notes
        for s in web_snippets:
            state.sources.append({"title": s["title"], "url": s["url"],
                                  "type": "web"})
        state.log(self.name, notes, n_web_sources=len(web_snippets))
        return AgentResult(self.name, notes, {"sources": web_snippets})
