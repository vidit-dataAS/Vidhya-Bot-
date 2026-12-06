"""Curriculum Planner Agent — learning roadmaps and personalized study plans."""
from __future__ import annotations

from ..graph.state import GraphState
from .base import Agent, AgentResult


class CurriculumAgent(Agent):
    name = "curriculum"
    role = "Curriculum Planner Agent"
    persona = (
        "You are a curriculum designer. Build a clear, week-by-week learning roadmap "
        "with milestones, resources, and checkpoints, as Markdown."
    )

    def run(self, state: GraphState) -> AgentResult:
        prompt = (
            f"Design a personalized learning roadmap for a {state.level} {state.role} "
            f"who wants to learn: {state.query}.\n"
            f"Include phases, weekly goals, suggested practice, and assessment checkpoints."
        )
        roadmap = self.think(prompt, max_tokens=800)
        state.answer = roadmap
        state.log(self.name, roadmap)
        return AgentResult(self.name, roadmap)
