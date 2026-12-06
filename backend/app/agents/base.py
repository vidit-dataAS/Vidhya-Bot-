"""Base class shared by every agent."""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Dict

from loguru import logger

from ..llm import Message, get_llm


@dataclass
class AgentResult:
    agent: str
    output: str
    data: Dict[str, Any] = field(default_factory=dict)


class Agent:
    """An autonomous agent with a role, a system persona, and an LLM."""

    name: str = "agent"
    role: str = "Generic agent"
    persona: str = "You are a helpful AI agent."

    def __init__(self):
        self.llm = get_llm()

    def think(self, prompt: str, *, system: str | None = None, **kw) -> str:
        msgs = [
            Message("system", system or self.persona),
            Message("user", prompt),
        ]
        logger.debug(f"[{self.name}] thinking ({self.llm.name})")
        return self.llm.complete(msgs, **kw).strip()

    def run(self, state: "GraphState") -> AgentResult:  # noqa: F821
        raise NotImplementedError
