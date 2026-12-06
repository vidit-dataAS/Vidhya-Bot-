"""SQL-backed user store (SQLite via the canonical schema in schema.sql).

Users persist across restarts in the same database file as the knowledge
store. In FULL mode this can be pointed at PostgreSQL (DATABASE_URL) — the
schema is portable and the API surface (`create`, `get`, `authenticate`)
stays the same.
"""
from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timezone
from typing import Optional

from ..core.security import hash_password, verify_password
from . import knowledge


@dataclass
class User:
    email: str
    name: str
    role: str
    password_hash: str


class UserStore:
    """Thin data-access layer over the `users` table."""

    def __init__(self):
        # Schema is applied by knowledge._init() at import time; seed a demo
        # account so the app is usable immediately (ignored if it exists).
        if not self.get("demo@vidhya.bot"):
            self.create("demo@vidhya.bot", "demo1234", "Demo Student", "student")

    def create(self, email: str, password: str, name: str, role: str) -> User:
        email = email.lower()
        now = datetime.now(timezone.utc).isoformat()
        pw_hash = hash_password(password)
        with knowledge._lock, knowledge._connect() as conn:
            existing = conn.execute(
                "SELECT 1 FROM users WHERE email = ?", (email,)
            ).fetchone()
            if existing:
                raise ValueError("User already exists")
            conn.execute(
                "INSERT INTO users (email, name, role, password_hash, created_at) "
                "VALUES (?, ?, ?, ?, ?)",
                (email, name, role, pw_hash, now),
            )
        return User(email=email, name=name, role=role, password_hash=pw_hash)

    def get(self, email: str) -> Optional[User]:
        with knowledge._lock, knowledge._connect() as conn:
            row = conn.execute(
                "SELECT email, name, role, password_hash FROM users WHERE email = ?",
                (email.lower(),),
            ).fetchone()
        if not row:
            return None
        return User(email=row["email"], name=row["name"], role=row["role"],
                    password_hash=row["password_hash"])

    def authenticate(self, email: str, password: str) -> Optional[User]:
        user = self.get(email)
        if user and verify_password(password, user.password_hash):
            return user
        return None


user_store = UserStore()
