# 🎓 Vidhya Bot — Multilingual Agentic AI Tutor System

> An enterprise-grade, multilingual **Agentic AI tutoring platform** built on Generative AI,
> a collaborative **multi-agent architecture**, and **Retrieval-Augmented Generation (RAG)**.

Vidhya Bot is not a single chatbot. It is an ecosystem of autonomous agents —
**Teacher, Research, Content, Assessment, Curriculum, Quality, Translation** and more —
that collaborate through a **LangGraph-style orchestration workflow** to teach, research,
generate study material, build quizzes, evaluate answers, and adapt to each learner.

---

## 📸 Overview

![Vidhya Bot — landing](docs/screenshots/home.jpg)

| 💬 Agentic Tutor | 📊 Learning Dashboard |
|:---:|:---:|
| ![Tutor chat with agent workflow](docs/screenshots/tutor-chat.jpg) | ![Learning dashboard](docs/screenshots/dashboard.jpg) |
| Multi-agent answers with a live **agent-workflow trace** (Intent → Planner → Retrieval → Teacher → Quality → Translation) | Live agent ecosystem, knowledge base & 14 supported languages |

### ▶️ YouTube Summarizer

![YouTube summarizer](docs/screenshots/summarizer.jpg)

> Paste a video link → agents fetch the transcript, summarize it in your language, and index it into RAG so you can ask follow-up questions in chat.

---

## ✨ Highlights

- 🤖 **Multi-agent ecosystem** — Intent → Planner → Research → Retrieval → Teacher → Assessment → Quality → Translation.
- 🧠 **RAG pipeline** — document ingestion, semantic search, knowledge-grounded answers (ChromaDB / FAISS + Sentence-Transformers).
- 🌐 **14 Indian languages** — Hindi, Gujarati, Marathi, Bengali, Tamil, Telugu, Kannada, Malayalam, Punjabi, Odia, Assamese, Urdu, Sanskrit, English — with auto language detection.
- 🗣️ **Voice tutoring** — Whisper-based speech-to-text endpoint + browser TTS read-aloud.
- ▶️ **YouTube summaries** — paste a video link; agents fetch the transcript, summarize it in your language, and index it into RAG so you can ask follow-up questions in chat.
- 🔍 **Web research automation** — Selenium / HTTP research agent for knowledge grounding.
- 🛡️ **Quality & hallucination checks** — a dedicated Quality Evaluation Agent reviews every response.
- 🔐 **Auth & RBAC** — JWT auth with Student / Teacher / Researcher / Professional roles, persisted in SQL (`backend/app/db/schema.sql`).
- 🎨 **Premium 3D UI** — Next.js 14 + TypeScript + Tailwind + framer-motion: interactive 3D hero, parallax tilt cards, glassmorphism, dark/light mode.

---

## 🧱 Tech stack (polyglot, two-tier)

| Tier | Language | Stack |
|------|----------|-------|
| **Frontend** | TypeScript / React | Next.js 14 (App Router), Tailwind CSS, framer-motion, shadcn-style components |
| **Backend** | Python | FastAPI, multi-agent orchestration (LangGraph-style), RAG, Whisper, JWT auth |
| **Database** | SQL | SQLite (default) / PostgreSQL (full) — canonical schema in `backend/app/db/schema.sql` |
| **Ops** | YAML / Bash / PowerShell | Docker + docker-compose, one-click launch scripts |

---

## 🚀 Online by default (real AI end-to-end)

This deployment is configured for **fully online / real** operation — no mock stand-ins:

- **LLM** → **Groq** (`llama-3.3-70b-versatile`) — fast hosted inference.
- **Embeddings** → **sentence-transformers** (`all-MiniLM-L6-v2`) — real semantic vectors.
- **Vector store** → **ChromaDB** (persistent on disk).

There is no silent fallback: if a provider is misconfigured the API errors clearly
rather than faking output. Set your Groq key in `backend/.env` (`GROQ_API_KEY=...`).

> The test suite runs against the same live providers as the app (real Groq
> inference, real embeddings) — there is no mock provider anywhere in the
> codebase. A valid `GROQ_API_KEY` and network access are required.

**First start downloads the embedding model (~90 MB) and installing the deps pulls
PyTorch (~250 MB).** This is expected for real embeddings.

---

## 📦 Architecture

```
                         ┌──────────────────────────────┐
        Browser  ──────▶ │  Next.js 14 (frontend :3000)  │
                         │  proxies /api/v1/* ───────────┼──┐
                         └──────────────────────────────┘  │
                                        ▼                  │
                         ┌──────────────────────────────┐  │
        User Query  ───▶ │   FastAPI  /api/v1/chat :8000 │◀─┘
                         └──────────────┬───────────────┘
                                        ▼
                         ┌──────────────────────────────┐
                         │  Orchestrator (LangGraph)     │
                         │                               │
                         │  Intent ▶ Planner ▶ Research  │
                         │     ▶ Retrieval(RAG) ▶ Teacher│
                         │     ▶ Assessment ▶ Quality    │
                         │     ▶ Translation ▶ Response  │
                         └──────────────┬───────────────┘
            ┌────────────┬──────────────┼───────────────┬───────────────┐
            ▼            ▼              ▼                ▼               ▼
        LLM Layer   Embeddings     Vector Store     Web Research     Whisper
     (Groq/Ollama/  (Sentence-     (Chroma/FAISS/   (Selenium/HTTP)  (Speech)
      OpenAI)        Transformers)   FAISS)
```

See [`docs/ARCHITECTURE.md`](docs/ARCHITECTURE.md) for the full breakdown and
[`docs/DEPLOYMENT.md`](docs/DEPLOYMENT.md) for production hosting.

---

## 🛠️ Quick Start

### One click (Windows)

Double-click **`RUN.bat`** — it launches backend + frontend in separate windows
and opens the app. (macOS/Linux: `./start-all.sh`)

### 1. Backend (live AI — needs your GROQ_API_KEY in backend/.env)

```bash
cd backend
python -m venv .venv
# Windows
.venv\Scripts\activate
# macOS/Linux
# source .venv/bin/activate

pip install -r requirements.txt
copy .env.example .env          # (cp on macOS/Linux)
uvicorn app.main:app --reload --port 8000
```

Open http://localhost:8000/docs for the interactive API.

Try it without the frontend:

```bash
curl -X POST http://localhost:8000/api/v1/chat ^
  -H "Content-Type: application/json" ^
  -d "{\"query\": \"Explain photosynthesis\", \"language\": \"hi\", \"role\": \"student\"}"
```

Summarize a YouTube video (transcript fetched live, summary in any language):

```bash
curl -X POST http://localhost:8000/api/v1/youtube/summarize ^
  -H "Content-Type: application/json" ^
  -d "{\"url\": \"https://www.youtube.com/watch?v=VIDEO_ID\", \"language\": \"hi\"}"
```

The transcript is auto-indexed into RAG, so afterwards you can ask follow-up
questions about the video in the chat. The in-app page lives at `/summarize`.

### 2. Frontend

```bash
cd frontend
npm install
npm run dev
```

Open http://localhost:3000.

### 3. Everything via Docker

```bash
docker compose up --build
```

Frontend on http://localhost:3000, API on http://localhost:8000.

---

## 🔁 Switching to real models

Edit `backend/.env`:

```env
# Groq (fast, free tier, no GPU) — get a key at https://console.groq.com/keys
LLM_PROVIDER=groq
LLM_MODEL=llama-3.3-70b-versatile      # or llama-3.1-8b-instant, gemma2-9b-it
GROQ_API_KEY=gsk_...

# Or a local Ollama model (free, self-hosted inference):
# LLM_PROVIDER=ollama
# LLM_MODEL=llama3

# Or any other OpenAI-compatible endpoint (OpenAI, Together, vLLM...):
# LLM_PROVIDER=openai
# OPENAI_API_KEY=sk-...
# LLM_MODEL=gpt-4o-mini

# Or local HuggingFace Transformers:
# LLM_PROVIDER=huggingface
# LLM_MODEL=mistralai/Mistral-7B-Instruct-v0.2

# Real embeddings + Chroma + LangGraph:
EMBEDDINGS_PROVIDER=sentence-transformers
VECTOR_BACKEND=chroma
USE_LANGGRAPH=true
```

Then `pip install -r requirements-full.txt`.

---

## 🗂️ Repo layout

```
Vidhya Bot/
├── backend/          FastAPI + multi-agent + RAG + speech + research (Python)
│   └── app/db/schema.sql   Canonical SQL schema (users, video knowledge)
├── frontend/         Next.js 14 + TS + Tailwind + framer-motion 3D UI
├── docs/             Architecture, deployment & roadmap docs
├── docker-compose.yml
├── start-all.ps1 / start-all.sh / RUN.bat
└── README.md
```

---

## ⚖️ Scope & honesty

This repository is a **production-shaped foundation**, not a finished commercial product.
The multi-agent workflow, RAG, multilingual layer, auth, and UI are real and runnable.
Heavy pieces (fine-tuned models, real-time collaboration, avatar) are wired as clean,
documented integration points rather than fully built. See [`docs/ROADMAP.md`](docs/ROADMAP.md).

---

## 📄 License

MIT — see [LICENSE](LICENSE).
