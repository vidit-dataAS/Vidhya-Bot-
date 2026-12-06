"""Orchestrator.

Two interchangeable implementations of the same agent graph:

* `LightweightOrchestrator` — a built-in, dependency-free runner that executes
  the agents in the order the Planner produced. Default; runs everywhere.
* `LangGraphOrchestrator` — wraps the same agents in a real LangGraph
  `StateGraph` when `USE_LANGGRAPH=true` and LangGraph is installed.

Workflow:
    Intent → Planner → [Research] → Retrieval → Teacher/Content/Assessment/Curriculum
            → Quality → Translation → Final Response
"""
from __future__ import annotations

from functools import lru_cache
from typing import Dict

from loguru import logger

from ..agents import (
    AssessmentAgent,
    ContentAgent,
    CurriculumAgent,
    IntentAgent,
    PlannerAgent,
    QualityAgent,
    ResearchAgent,
    RetrievalAgent,
    TeacherAgent,
    TranslationAgent,
)
from ..config import settings
from .state import GraphState

# Registry mapping plan-step name -> agent instance (built lazily/once).
def _build_registry() -> Dict[str, object]:
    return {
        "research": ResearchAgent(),
        "retrieval": RetrievalAgent(),
        "teacher": TeacherAgent(),
        "content": ContentAgent(),
        "assessment": AssessmentAgent(),
        "curriculum": CurriculumAgent(),
        "quality": QualityAgent(),
        "translation": TranslationAgent(),
    }


class LightweightOrchestrator:
    name = "lightweight"

    def __init__(self):
        self.intent = IntentAgent()
        self.planner = PlannerAgent()
        self.agents = _build_registry()

    def run(self, state: GraphState) -> GraphState:
        # Intent + planner run first. If the LLM hiccups here (e.g. a rate
        # limit), fall back to sensible defaults instead of crashing the whole
        # request with a 500 — the downstream agents can still produce an answer.
        try:
            self.intent.run(state)
        except Exception as exc:
            logger.error(f"Intent agent failed: {exc}")
            state.log("intent", f"error: {exc}")
            if not state.intent:
                state.intent = "explain"
        try:
            self.planner.run(state)
        except Exception as exc:
            logger.error(f"Planner agent failed: {exc}")
            state.log("planner", f"error: {exc}")
        if not state.plan:
            state.plan = ["retrieval", "teacher", "quality", "translation"]
        for step in state.plan:
            agent = self.agents.get(step)
            if agent is None:
                continue
            try:
                agent.run(state)
            except Exception as exc:  # pragma: no cover
                logger.error(f"Agent '{step}' failed: {exc}")
                state.log(step, f"error: {exc}")
        if not state.final_response:
            state.final_response = state.answer
        return state


class LangGraphOrchestrator:
    """Same agents, wired into a real LangGraph StateGraph."""

    name = "langgraph"

    def __init__(self):
        from langgraph.graph import END, StateGraph  # type: ignore

        self.intent = IntentAgent()
        self.planner = PlannerAgent()
        self.agents = _build_registry()

        g = StateGraph(dict)

        def intent_node(s):
            st = s["state"]; self.intent.run(st); self.planner.run(st); return s

        def make_node(step):
            def node(s):
                ag = self.agents.get(step)
                if ag and step in s["state"].plan:
                    ag.run(s["state"])
                return s
            return node

        g.add_node("intent", intent_node)
        for step in self.agents:
            g.add_node(step, make_node(step))
        g.set_entry_point("intent")
        order = ["research", "retrieval", "teacher", "content", "assessment",
                 "curriculum", "quality", "translation"]
        g.add_edge("intent", order[0])
        for a, b in zip(order, order[1:]):
            g.add_edge(a, b)
        g.add_edge(order[-1], END)
        self._app = g.compile()

    def run(self, state: GraphState) -> GraphState:
        self._app.invoke({"state": state})
        if not state.final_response:
            state.final_response = state.answer
        return state


@lru_cache
def get_orchestrator():
    if settings.use_langgraph:
        try:
            logger.info("Using LangGraph orchestrator.")
            return LangGraphOrchestrator()
        except Exception as exc:  # pragma: no cover
            logger.warning(f"LangGraph unavailable ({exc}); using lightweight orchestrator.")
    return LightweightOrchestrator()


def run_workflow(state: GraphState) -> GraphState:
    return get_orchestrator().run(state)
