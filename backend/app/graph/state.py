"""Shared state object that flows through the agent graph."""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Dict, List


@dataclass
class GraphState:
    # input
    query: str
    role: str = "student"           # student | teacher | researcher | professional
    language: str = "en"            # target output language
    detected_language: str = "en"
    level: str = "beginner"         # beginner | intermediate | advanced

    # working memory filled in by agents
    intent: str = "explain"
    needs_research: bool = False
    plan: List[str] = field(default_factory=list)
    research_notes: str = ""
    video_title: str = ""
    rag_context: str = ""
    sources: List[Dict[str, Any]] = field(default_factory=list)
    answer: str = ""
    quiz: Dict[str, Any] = field(default_factory=dict)
    quality: Dict[str, Any] = field(default_factory=dict)

    # final
    final_response: str = ""

    # trace of which agents ran (for the UI timeline)
    trace: List[Dict[str, Any]] = field(default_factory=list)

    def log(self, agent: str, output: str, **data: Any) -> None:
        self.trace.append({"agent": agent, "summary": output[:200], **data})

    def to_dict(self) -> Dict[str, Any]:
        return {
            "query": self.query,
            "role": self.role,
            "language": self.language,
            "detected_language": self.detected_language,
            "level": self.level,
            "intent": self.intent,
            "plan": self.plan,
            "answer": self.answer,
            "quiz": self.quiz,
            "quality": self.quality,
            "sources": self.sources,
            "final_response": self.final_response,
            "trace": self.trace,
        }
