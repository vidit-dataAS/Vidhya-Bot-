"""Health & system info."""
from __future__ import annotations

from fastapi import APIRouter

from ...config import settings
from ...graph.workflow import get_orchestrator
from ...languages import LANGUAGES
from ...llm import get_llm
from ...rag import get_vector_store

router = APIRouter(tags=["system"])


@router.get("/health")
def health():
    return {"status": "ok", "app": settings.app_name}


@router.get("/info")
def info():
    return {
        "app": settings.app_name,
        "environment": settings.environment,
        "llm_provider": get_llm().name,
        "llm_model": settings.llm_model,
        "embeddings_provider": settings.embeddings_provider,
        "vector_backend": settings.vector_backend,
        "orchestrator": get_orchestrator().name,
        "whisper_enabled": True,
        "web_research_enabled": True,
        "documents_indexed": get_vector_store().count(),
        "supported_languages": [
            {"code": c, **v} for c, v in LANGUAGES.items()
        ],
    }


@router.get("/languages")
def languages():
    return [{"code": c, **v} for c, v in LANGUAGES.items()]
