"""Persistent knowledge store for summarised YouTube videos.

A lightweight SQLite database (stdlib only — no extra deps) that remembers every
video the user has summarised: the link, the generated summary, and the full
transcript. This gives the project long-term memory:

* The transcripts are re-ingested into the RAG vector store on startup, so the
  Tutor can answer follow-up questions about previously summarised videos even
  after a restart (and even if the Chroma index is rebuilt).
* The summaries can be listed back to the user as a "history".

The API surface (`save_summary`, `list_summaries`, `all_transcripts`) is small
so it can later be swapped for Postgres/SQLAlchemy without touching callers.
"""
from __future__ import annotations

import os
import sqlite3
import threading
from datetime import datetime, timezone
from typing import Dict, List, Optional

from loguru import logger

# Store the DB next to the Chroma data so everything persistent lives together.
_DB_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(__file__))), "data")
_DB_PATH = os.path.join(_DB_DIR, "knowledge.db")

_lock = threading.Lock()


def _connect() -> sqlite3.Connection:
    os.makedirs(_DB_DIR, exist_ok=True)
    conn = sqlite3.connect(_DB_PATH, check_same_thread=False)
    conn.row_factory = sqlite3.Row
    return conn


_SCHEMA_PATH = os.path.join(os.path.dirname(__file__), "schema.sql")


def apply_schema(conn: sqlite3.Connection) -> None:
    """Apply the canonical SQL schema (idempotent — see schema.sql)."""
    with open(_SCHEMA_PATH, encoding="utf-8") as f:
        conn.executescript(f.read())


def _init() -> None:
    with _lock, _connect() as conn:
        apply_schema(conn)
    logger.info(f"Knowledge DB ready at {_DB_PATH}")


_init()


def save_summary(
    *,
    video_id: Optional[str],
    url: Optional[str],
    title: Optional[str],
    language: str,
    summary: str,
    transcript: str,
) -> int:
    """Insert (or update if the video already exists). Returns the row id."""
    now = datetime.now(timezone.utc).isoformat()
    with _lock, _connect() as conn:
        if video_id:
            existing = conn.execute(
                "SELECT id FROM youtube_knowledge WHERE video_id = ?", (video_id,)
            ).fetchone()
            if existing:
                conn.execute(
                    """UPDATE youtube_knowledge
                       SET url=?, title=?, language=?, summary=?, transcript=?, created_at=?
                       WHERE id=?""",
                    (url, title, language, summary, transcript, now, existing["id"]),
                )
                return int(existing["id"])
        cur = conn.execute(
            """INSERT INTO youtube_knowledge
               (video_id, url, title, language, summary, transcript, created_at)
               VALUES (?, ?, ?, ?, ?, ?, ?)""",
            (video_id, url, title, language, summary, transcript, now),
        )
        return int(cur.lastrowid)


def list_summaries(limit: int = 50) -> List[Dict]:
    """Most-recent summaries first (without the heavy transcript field)."""
    with _lock, _connect() as conn:
        rows = conn.execute(
            """SELECT id, video_id, url, title, language, summary, created_at
               FROM youtube_knowledge ORDER BY id DESC LIMIT ?""",
            (limit,),
        ).fetchall()
    return [dict(r) for r in rows]


def all_transcripts() -> List[Dict]:
    """Every stored (video_id, title, transcript) — used to re-seed RAG."""
    with _lock, _connect() as conn:
        rows = conn.execute(
            "SELECT video_id, title, transcript FROM youtube_knowledge "
            "WHERE transcript IS NOT NULL AND transcript != ''"
        ).fetchall()
    return [dict(r) for r in rows]


def count() -> int:
    with _lock, _connect() as conn:
        return int(conn.execute("SELECT COUNT(*) FROM youtube_knowledge").fetchone()[0])
