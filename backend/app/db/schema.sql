-- ===========================================================================
-- Vidhya Bot — canonical database schema (SQLite dialect).
--
-- This file is the single source of truth for the persistent store. It is
-- executed on startup by app/db/{knowledge,users}.py via executescript(),
-- and can be applied to PostgreSQL in FULL mode with minor type changes
-- (AUTOINCREMENT -> GENERATED ALWAYS AS IDENTITY, TEXT timestamps -> TIMESTAMPTZ).
-- Every statement is idempotent (IF NOT EXISTS) so re-running is safe.
-- ===========================================================================

-- Registered accounts (JWT auth + RBAC). Passwords are PBKDF2 hashes —
-- never plaintext.
CREATE TABLE IF NOT EXISTS users (
    id            INTEGER PRIMARY KEY AUTOINCREMENT,
    email         TEXT    NOT NULL UNIQUE,
    name          TEXT    NOT NULL,
    role          TEXT    NOT NULL DEFAULT 'student'
                  CHECK (role IN ('student', 'teacher', 'researcher', 'professional')),
    password_hash TEXT    NOT NULL,
    created_at    TEXT    NOT NULL
);

CREATE INDEX IF NOT EXISTS idx_users_role ON users(role);

-- Long-term memory for summarised YouTube videos. Transcripts are re-ingested
-- into the RAG vector store on startup so the Tutor remembers them.
CREATE TABLE IF NOT EXISTS youtube_knowledge (
    id            INTEGER PRIMARY KEY AUTOINCREMENT,
    video_id      TEXT,
    url           TEXT,
    title         TEXT,
    language      TEXT,
    summary       TEXT,
    transcript    TEXT,
    created_at    TEXT
);

-- Avoid storing the same video twice.
CREATE UNIQUE INDEX IF NOT EXISTS idx_video_id
    ON youtube_knowledge(video_id) WHERE video_id IS NOT NULL;
