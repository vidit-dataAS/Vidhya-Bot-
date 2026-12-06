"""Task Planning Agent — turns the request into an ordered execution plan."""
from __future__ import annotations

from ..graph.state import GraphState
from .base import Agent, AgentResult

# Maps intent -> the downstream agents the orchestrator should run.
PLAN_BY_INTENT = {
    "explain": ["retrieval", "teacher", "quality", "translation"],
    "notes": ["retrieval", "content", "quality", "translation"],
    "quiz": ["retrieval", "assessment", "quality", "translation"],
    "assessment": ["assessment", "quality", "translation"],
    "curriculum": ["curriculum", "quality", "translation"],
    "research": ["research", "retrieval", "teacher", "quality", "translation"],
}


class PlannerAgent(Agent):
    name = "planner"
    role = "Task Planning Agent"
    persona = "You design a concise, ordered plan of steps to fulfil a learning request."

    def run(self, state: GraphState) -> AgentResult:
        plan = list(PLAN_BY_INTENT.get(state.intent, PLAN_BY_INTENT["explain"]))
        if state.needs_research and "research" not in plan:
            plan.insert(0, "research")
        state.plan = plan
        summary = " → ".join(plan)
        state.log(self.name, summary, plan=plan)
        return AgentResult(self.name, summary, {"plan": plan})
