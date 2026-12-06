"""Knowledge Retrieval Agent — RAG over the vector store."""
from __future__ import annotations

from ..graph.state import GraphState
from ..rag import get_rag
from .base import Agent, AgentResult


class RetrievalAgent(Agent):
    name = "retrieval"
    role = "Knowledge Retrieval Agent"
    persona = "You retrieve the most relevant knowledge-base passages for a query."

    def run(self, state: GraphState) -> AgentResult:
        rag = get_rag()
        context, docs = rag.build_context(state.query, k=4)
        state.rag_context = context
        for d in docs:
            state.sources.append({
                "title": d.metadata.get("source", "knowledge-base"),
                "snippet": d.text[:160],
                "score": round(d.score, 3),
                "type": "kb",
            })
        summary = f"retrieved {len(docs)} passage(s)" if docs else "no KB matches"
        state.log(self.name, summary, retrieved=len(docs))
        return AgentResult(self.name, summary, {"retrieved": len(docs)})
