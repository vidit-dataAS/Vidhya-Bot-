#!/usr/bin/env bash
# ===========================================================================
#  Vidhya Bot — one-command launcher (macOS / Linux)
#  Starts the FastAPI backend (:8000) and the Next.js frontend (:3000).
#  First run installs dependencies automatically. Ctrl+C stops both.
# ===========================================================================
set -euo pipefail
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

echo "=============================================="
echo "  Vidhya Bot - Agentic AI Tutor launcher"
echo "=============================================="

# --- backend ---------------------------------------------------------------
cd "$ROOT/backend"
if [ ! -d .venv ]; then
  echo "[1/2] Creating venv + installing backend deps (one-time)..."
  python3 -m venv .venv
  ./.venv/bin/pip install --upgrade pip
  ./.venv/bin/pip install -r requirements.txt
fi
[ -f .env ] || cp .env.example .env
./.venv/bin/python -m uvicorn app.main:app --host 0.0.0.0 --port 8000 &
BACKEND_PID=$!
echo "  Backend  -> http://localhost:8000 (docs at /docs)"

# --- frontend ---------------------------------------------------------------
cd "$ROOT/frontend"
if [ ! -d node_modules ]; then
  echo "[2/2] Installing frontend deps (one-time)..."
  npm install --no-audit --no-fund
fi
[ -f .env.local ] || cp .env.local.example .env.local
npm run dev &
FRONTEND_PID=$!
echo "  Frontend -> http://localhost:3000"

trap 'echo "Stopping..."; kill $BACKEND_PID $FRONTEND_PID 2>/dev/null || true' INT TERM
wait
