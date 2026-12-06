"""Assessment Agent — generates quizzes and evaluates answers."""
from __future__ import annotations

import json

from ..graph.state import GraphState
from .base import Agent, AgentResult


class AssessmentAgent(Agent):
    name = "assessment"
    role = "Assessment Agent"
    persona = (
        "You are an assessment designer. When asked for a quiz, respond ONLY with "
        "JSON of the form {\"title\": str, \"questions\": [{\"question\": str, "
        "\"options\": [str,str,str,str], \"answer_index\": int, \"explanation\": str}]}."
    )

    def run(self, state: GraphState) -> AgentResult:
        if state.intent == "assessment":
            return self._evaluate(state)
        return self._quiz(state)

    def _quiz(self, state: GraphState) -> AgentResult:
        context = state.rag_context or state.research_notes
        context_block = ("Context:\n" + context + "\n") if context else ""
        prompt = (
            f"Create a 5-question multiple-choice quiz on: {state.query}. "
            f"Difficulty: {state.level}.\n"
            f"{context_block}"
            f"Return JSON only."
        )
        raw = self.think(prompt, max_tokens=900)
        quiz = _safe_json(raw)
        state.quiz = quiz
        n = len(quiz.get("questions", []))
        state.answer = f"Generated a quiz with {n} question(s)."
        state.log(self.name, state.answer, questions=n)
        return AgentResult(self.name, state.answer, {"quiz": quiz})

    def _evaluate(self, state: GraphState) -> AgentResult:
        prompt = (
            "Evaluate the student's submission. Provide strengths, gaps, a corrected "
            f"explanation, and a score out of 10.\n\nSubmission:\n{state.query}"
        )
        feedback = self.think(prompt,
                              system="You are a fair, constructive grader.",
                              max_tokens=600)
        state.answer = feedback
        state.log(self.name, feedback)
        return AgentResult(self.name, feedback)


def _safe_json(text: str) -> dict:
    start, end = text.find("{"), text.rfind("}")
    try:
        return json.loads(text[start : end + 1])
    except Exception:
        return {"title": "Quiz", "questions": []}
