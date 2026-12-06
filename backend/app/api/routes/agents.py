"""Agent introspection + translation utility routes."""
from __future__ import annotations

from fastapi import APIRouter

from ...agents import (
    AssessmentAgent,
    ContentAgent,
    CurriculumAgent,
    IntentAgent,
    PlannerAgent,
    QualityAgent,
    ResearchAgent,
    RetrievalAgent,
    TeacherAgent,
    TranslationAgent,
    YouTubeSummaryAgent,
)
from ...languages import language_name
from ...schemas import TranslateRequest, TranslateResponse

router = APIRouter(prefix="/agents", tags=["agents"])

_ALL = [
    IntentAgent, PlannerAgent, ResearchAgent, RetrievalAgent, TeacherAgent,
    ContentAgent, AssessmentAgent, CurriculumAgent, QualityAgent, TranslationAgent,
    YouTubeSummaryAgent,
]


@router.get("")
def list_agents():
    """Describe the agent roster powering the workflow."""
    return [{"name": a.name, "role": a.role, "persona": a.persona} for a in _ALL]


@router.post("/translate", response_model=TranslateResponse)
def translate(req: TranslateRequest):
    agent = TranslationAgent()
    prompt = (
        f"Translate the following into {language_name(req.target_language)} "
        f"({req.target_language}). Return only the translation.\n\n{req.text}"
    )
    out = agent.think(prompt, max_tokens=1200)
    return TranslateResponse(translated=out, target_language=req.target_language)
