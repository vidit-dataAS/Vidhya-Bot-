# Architecture

Vidhya Bot is a two-tier system: a **FastAPI** backend hosting the multi-agent
brain, and a **Next.js 14** frontend. Everything is designed around a single rule:
**every output comes from a live model or service — no mock layer exists.**

## High-level flow

```
Browser ──HTTP──▶ Next.js (proxy /api/*) ──▶ FastAPI ──▶ Orchestrator ──▶ Agents
                                                              │
                              ┌───────────────┬───────────────┼───────────────┐
                              ▼               ▼               ▼               ▼
                          LLM layer      Embeddings      Vector store     Whisper / Selenium
```

## Backend modules (`backend/app`)

| Module | Responsibility |
|--------|----------------|
| `config.py` | Pydantic settings from `.env`. |
| `llm/` | Provider-agnostic LLM interface: `groq`, `ollama`, `openai`, `huggingface`. Provider errors raise `LLMError` and surface as HTTP 503. |
| `embeddings/` | Text embeddings via `sentence-transformers` (real semantic vectors). |
| `rag/` | Chunking, persistent Chroma vector store, retrieval, context building. |
| `agents/` | The 10 autonomous agents (see below). Each has a role, persona and `run(state)`. |
| `graph/` | `GraphState` (shared memory) + orchestrator (`lightweight` or `langgraph`). |
| `languages/` | 14-language registry + script-based auto-detection. |
| `speech/` | Whisper transcription service. |
| `research/` | Selenium/HTTP web research automation. |
| `core/security.py` | JWT + PBKDF2 password hashing + RBAC roles. |
| `db/` | SQL persistence: canonical `schema.sql`, SQLite-backed users + video knowledge. |
| `api/routes/` | REST endpoints. |

## The agent graph

```
Intent ─▶ Planner ─▶ [Research] ─▶ Retrieval ─▶ {Teacher | Content | Assessment | Curriculum}
        ─▶ Quality ─▶ Translation ─▶ Final response
```

- **Intent** classifies the request (explain / notes / quiz / assessment / curriculum / research).
- **Planner** maps the intent to the exact sequence of downstream agents.
- **Research** (optional) gathers external knowledge (Selenium or HTTP).
- **Retrieval** runs RAG over the vector store.
- **Teacher / Content / Assessment / Curriculum** produce the actual output.
- **Quality** reviews for grounding & hallucination risk.
- **Translation** renders the final answer in the target Indian language.

State flows through a single `GraphState` dataclass; every agent appends to
`state.trace`, which the UI renders as a live "agent workflow" timeline.

## Two orchestrators, one graph

`USE_LANGGRAPH=false` (default) uses `LightweightOrchestrator` — a dependency-free
runner. Set `USE_LANGGRAPH=true` to execute the identical agents inside a real
LangGraph `StateGraph`. The agents don't change; only the executor does.

## Online-only by design

Every layer performs a live call: Groq (or Ollama/OpenAI/HF) for generation,
sentence-transformers for embeddings, ChromaDB for persistence, DuckDuckGo for
web research, Whisper for speech. There is no mock layer and no offline branch —
a misconfigured provider fails loudly with a clear error instead of degrading.
