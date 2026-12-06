"""LLM provider interface."""
from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass
from typing import List, Optional


@dataclass
class Message:
    role: str  # system | user | assistant
    content: str


class LLM(ABC):
    """Common interface every provider implements."""

    name: str = "base"

    @abstractmethod
    def complete(
        self,
        messages: List[Message],
        *,
        temperature: Optional[float] = None,
        max_tokens: Optional[int] = None,
    ) -> str:
        """Return a single completion string for a chat-style message list."""
        raise NotImplementedError

    def system_user(
        self, system: str, user: str, **kwargs
    ) -> str:
        """Convenience helper for a system + user prompt."""
        return self.complete(
            [Message("system", system), Message("user", user)], **kwargs
        )
