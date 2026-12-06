"""Centralised settings, loaded from environment / .env."""
from __future__ import annotations

from functools import lru_cache
from typing import List

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env", env_file_encoding="utf-8", extra="ignore"
    )

    app_name: str = "Vidhya Bot"
    environment: str = "development"
    debug: bool = True
    api_prefix: str = "/api/v1"
    cors_origins: str = "http://localhost:3000,http://127.0.0.1:3000"

    # Security
    jwt_secret: str = "change-me"
    jwt_algorithm: str = "HS256"
    access_token_expire_minutes: int = 1440

    # LLM — online-only. A real provider is required; missing keys fail loudly.
    llm_provider: str = "groq"  # groq | ollama | openai | huggingface
    llm_model: str = "llama-3.3-70b-versatile"
    llm_temperature: float = 0.4
    llm_max_tokens: int = 1024
    ollama_base_url: str = "http://localhost:11434"
    # Ollama tuning. num_ctx sizes the context window (big enough to summarise a
    # whole normal-length transcript in ONE pass); keep_alive keeps the model
    # resident in VRAM so it doesn't cold-reload (~several seconds) between calls.
    ollama_num_ctx: int = 8192
    ollama_keep_alive: str = "30m"
    openai_api_key: str = ""
    openai_base_url: str = "https://api.openai.com/v1"
    groq_api_key: str = ""
    groq_base_url: str = "https://api.groq.com/openai/v1"

    # Embeddings / RAG — real semantic vectors, persistent store.
    embeddings_provider: str = "sentence-transformers"
    embeddings_model: str = "sentence-transformers/all-MiniLM-L6-v2"
    vector_backend: str = "chroma"  # chroma | faiss
    chroma_dir: str = "./data/chroma"

    # Orchestration
    use_langgraph: bool = False

    # Speech — Whisper transcription is always live (requires ffmpeg on PATH).
    whisper_model: str = "base"
    # Optional explicit path to the folder containing ffmpeg.exe. Leave blank to
    # auto-detect (PATH, then common winget/choco install locations).
    ffmpeg_dir: str = ""

    # YouTube transcript fallback — YouTube frequently IP-blocks the direct
    # youtube-transcript-api (HTTP 429). When that happens we fall back to yt-dlp,
    # which is far more robust and can send authenticated requests via cookies.
    #   - yt_cookies_file:       path to an exported Netscape cookies.txt
    #   - yt_cookies_from_browser: a browser name (e.g. "chrome") to read live
    #     cookies from. Note: on Windows the browser must usually be CLOSED, as it
    #     locks its cookie database. Prefer yt_cookies_file if the browser stays open.
    yt_cookies_file: str = ""
    yt_cookies_from_browser: str = ""

    # External stores (optional)
    database_url: str = ""
    redis_url: str = ""

    @property
    def cors_origin_list(self) -> List[str]:
        return [o.strip() for o in self.cors_origins.split(",") if o.strip()]


@lru_cache
def get_settings() -> Settings:
    return Settings()


settings = get_settings()
