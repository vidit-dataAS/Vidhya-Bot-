# Roadmap & honest status

This repo is a **production-shaped foundation**. Here's exactly what is real,
what is stubbed, and what is intentionally left as an integration point.

## ✅ Implemented & runnable

- FastAPI backend with full REST API (`/docs`).
- 10-agent ecosystem + orchestrator (lightweight **and** LangGraph variants).
- Intent → plan → research → RAG → generate → quality → translate workflow.
- RAG: chunking, embeddings, vector search (in-memory + ChromaDB).
- 14-language registry + automatic script-based language detection.
- JWT auth, RBAC roles, register/login/profile.
- Whisper transcription endpoint (lazy-loaded in full mode).
- YouTube video summarization: live transcript fetch (`youtube-transcript-api`), map-reduce summarization, multilingual output, and auto-ingestion into RAG for follow-up Q&A. UI at `/summarize`.
- Selenium web-research module (toggle in full mode).
- Next.js 14 UI: 3D landing, chat (with agent trace + interactive quizzes), summarizer, dashboard, dark mode.
- SQL persistence: canonical schema.sql, SQLite-backed users + video knowledge.
- Docker / docker-compose for the whole stack.
- Backend smoke-test suite.

## 🔌 Wired but needs real backends to shine

- **LLM providers** — Groq (default), Ollama, OpenAI-compatible, HuggingFace — all live.
- **Real embeddings / Chroma** — set `EMBEDDINGS_PROVIDER=sentence-transformers`, `VECTOR_BACKEND=chroma`.
- **PostgreSQL user store** — default is SQLite (schema.sql); swap `app/db/users.py` for SQLAlchemy.
- **Redis caching** — `REDIS_URL` is read but caching hooks are not yet wired.

## 🚧 Not built (future work)

- AI tutor avatar / lip-synced voice output (TTS).
- Real-time collaboration & shared study rooms (needs WebSockets + presence).
- Long-term learner progress tracking & analytics persistence.
- Fine-tuned domain models and previous-paper analysis datasets.
- Pinecone / Weaviate adapters (only Chroma + FAISS-ready interface today).
- Production OAuth providers (JWT email/password is implemented).

## Suggested next steps

1. `LLM_PROVIDER=ollama` + `ollama pull llama3` for real generation.
2. `EMBEDDINGS_PROVIDER=sentence-transformers` + `VECTOR_BACKEND=chroma` for real RAG.
3. Replace the in-memory user store with PostgreSQL + Alembic migrations.
4. Add a TTS service for spoken answers to complete the voice loop.
