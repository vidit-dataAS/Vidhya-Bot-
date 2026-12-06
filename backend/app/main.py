"""Vidhya Bot — FastAPI application entrypoint."""
from __future__ import annotations

from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from loguru import logger

from .config import settings
from .api.routes import agents, auth, chat, health, rag, speech, youtube
from .db import knowledge
from .rag import get_rag


def _reingest_remembered_videos() -> int:
    """Re-add every previously summarised video (summary + transcript) into RAG so
    the Tutor remembers them across restarts."""
    rag = get_rag()
    total = 0
    # Clean summaries first — these are what the Tutor most often answers from.
    for row in knowledge.list_summaries(limit=500):
        vid = row.get("video_id")
        label = row.get("title") or (f"video {vid}" if vid else "summarized video")
        summary = row.get("summary")
        if not summary:
            continue
        doc = f"youtube-summary:{vid}" if vid else None
        try:
            total += rag.ingest(
                f"Summary of the video '{label}':\n\n{summary}",
                {"source": f"youtube-summary:{vid or label}", "title": label},
                doc_id=doc,
            )
        except Exception as exc:  # pragma: no cover
            logger.warning(f"Re-ingest (summary) failed for {label}: {exc}")
    # Then the raw transcripts for finer-grained follow-ups.
    for row in knowledge.all_transcripts():
        vid = row.get("video_id")
        source = f"youtube:{vid}" if vid else "youtube-transcript"
        try:
            total += rag.ingest(
                row["transcript"],
                {"source": source, "title": row.get("title") or ""},
                doc_id=source if vid else None,
            )
        except Exception as exc:  # pragma: no cover
            logger.warning(f"Re-ingest failed for {source}: {exc}")
    return total


@asynccontextmanager
async def lifespan(app: FastAPI):
    logger.info(f"Starting {settings.app_name} ({settings.environment})")
    remembered = _reingest_remembered_videos()
    if remembered:
        logger.info(f"Re-ingested {remembered} chunk(s) from {knowledge.count()} "
                    f"remembered video(s).")
    yield
    logger.info("Shutting down.")


app = FastAPI(
    title="Vidhya Bot API",
    description="Multilingual Agentic AI Tutor — multi-agent + RAG + speech.",
    version="0.1.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origin_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Mount routers under the API prefix.
for r in (health.router, auth.router, chat.router, rag.router,
          speech.router, agents.router, youtube.router):
    app.include_router(r, prefix=settings.api_prefix)


@app.get("/")
def root():
    return {
        "name": settings.app_name,
        "docs": "/docs",
        "api": settings.api_prefix,
        "message": "Welcome to Vidhya Bot — the multilingual Agentic AI Tutor.",
    }
