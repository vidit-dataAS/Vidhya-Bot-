# Deployment Guide

Vidhya Bot ships as two independently deployable services:

| Service | Tech | Port | Image |
|---------|------|------|-------|
| `backend` | Python 3.11 / FastAPI / uvicorn | 8000 | `backend/Dockerfile` |
| `frontend` | Node 20 / Next.js 14 (standalone) | 3000 | `frontend/Dockerfile` |

The frontend proxies `/api/v1/*` to the backend (`BACKEND_URL`), so the browser
only ever talks to the frontend origin — no CORS headaches in production.

---

## 1. Docker Compose (single VM / VPS)

The fastest production-shaped deployment:

```bash
# demo mode (mock LLM, in-memory vectors — no keys needed)
docker compose up --build -d

# real mode (Groq + persistent Chroma)
LLM_PROVIDER=groq GROQ_API_KEY=gsk_... \
EMBEDDINGS_PROVIDER=sentence-transformers VECTOR_BACKEND=chroma \
docker compose up --build -d
```

- Frontend → http://your-host:3000, API docs → http://your-host:8000/docs
- Backend data (SQLite DB + Chroma index) persists in the `backend-data` volume.
- FULL mode extras: `docker compose --profile full up -d` adds PostgreSQL + Redis.

Put a reverse proxy (Caddy / nginx / Traefik) in front for TLS:

```
your-domain.com        -> frontend:3000
your-domain.com/api/v1 -> backend:8000   (optional; the frontend proxy also works)
```

## 2. Managed hosting (split tiers)

### Frontend → Vercel

1. Import the repo in Vercel, set **Root Directory** to `frontend/`.
2. Add env var `BACKEND_URL=https://<your-backend-host>`.
3. Deploy — Vercel runs `next build` automatically.

### Backend → Render (one-click Blueprint)

The repo ships a [`render.yaml`](../render.yaml) Blueprint, so the fastest path is:

1. Push this repo to GitHub.
2. In Render → **New → Blueprint**, pick the repo. Render reads `render.yaml`,
   builds `backend/Dockerfile`, and wires every env var below automatically.
3. Set the one secret it asks for: **`GROQ_API_KEY`** (free key at
   <https://console.groq.com/keys>). `JWT_SECRET` is auto-generated.
4. After it deploys, set **`CORS_ORIGINS`** to your real frontend origin
   (e.g. `https://vidhya-bot.vercel.app`) and redeploy.

The Dockerfile's `CMD` binds the platform-provided `$PORT` (shell-form, falls
back to 8000 locally), so Render / Railway / Fly all work without changes.

> **RAM:** `sentence-transformers` pulls PyTorch (~1GB+ resident). The free /
> starter tiers (512MB) can OOM on boot — if the service crashes with
> *out of memory*, bump the instance to **Standard (2GB)** in the dashboard.

### Backend → Railway / Fly.io (manual Docker)

1. Point the service at `backend/` (it has its own Dockerfile).
2. Set env vars from `backend/.env.example`:
   - `LLM_PROVIDER=groq`, `GROQ_API_KEY=...`
   - `EMBEDDINGS_PROVIDER=sentence-transformers`, `VECTOR_BACKEND=chroma`
   - `JWT_SECRET=<long random string>`  ← **change in production**
   - `CORS_ORIGINS=https://<your-frontend-domain>`
3. (Optional) Attach a persistent disk mounted at `/app/data` (SQLite + Chroma
   live there). Without one, the knowledge base is ephemeral and resets on
   redeploy — fine for a demo.

### Wiring the Vercel frontend to the hosted backend

Two ways to connect them — pick one:

- **Server-side proxy (no CORS):** set `BACKEND_URL=https://<backend-host>` on
  Vercel. The frontend rewrites `/api/v1/*` to the backend; the browser only
  ever sees the Vercel origin.
- **Direct browser calls:** set `NEXT_PUBLIC_API_BASE_URL=https://<backend-host>/api/v1`.
  The browser then calls the backend directly, so the backend's `CORS_ORIGINS`
  **must** list your Vercel domain.

## 3. Environment reference

Backend (`backend/.env.example` is the template):

| Var | Purpose | Production value |
|-----|---------|------------------|
| `LLM_PROVIDER` | groq / ollama / openai / huggingface (all live) | `groq` |
| `GROQ_API_KEY` | Groq inference key | *(secret)* |
| `EMBEDDINGS_PROVIDER` | sentence-transformers (real vectors) | `sentence-transformers` |
| `VECTOR_BACKEND` | chroma (persistent) | `chroma` |
| `JWT_SECRET` | signs auth tokens | long random string |
| `CORS_ORIGINS` | allowed browser origins | your frontend URL |
| Whisper | speech-to-text is always live | needs ffmpeg on PATH / in image |

Frontend (`frontend/.env.local.example`):

| Var | Purpose |
|-----|---------|
| `BACKEND_URL` | Where `/api/v1/*` rewrites point. Baked at build time in Docker (`--build-arg BACKEND_URL=...`), read at boot with `next start`. |

## 4. Database

- **Default:** SQLite at `backend/data/knowledge.db` — schema is applied
  automatically from [`backend/app/db/schema.sql`](../backend/app/db/schema.sql)
  (users + youtube_knowledge tables, idempotent).
- **FULL mode:** apply the same schema to the compose `postgres` service
  (adjust `AUTOINCREMENT` → identity columns) and set `DATABASE_URL`.

## 5. Production checklist

- [ ] `JWT_SECRET` rotated away from the dev default
- [ ] Real API keys set **only** as environment secrets (never committed)
- [ ] `CORS_ORIGINS` restricted to the real frontend domain
- [ ] Persistent volume mounted at `backend/data`
- [ ] TLS terminated at a reverse proxy / platform edge
- [ ] `pytest backend/tests` and `npm run build` green before shipping
