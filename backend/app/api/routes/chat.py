"""Chat route — the main entry point into the multi-agent workflow."""
from __future__ import annotations

from fastapi import APIRouter, HTTPException
from loguru import logger

from ...graph import GraphState
from ...graph.workflow import run_workflow
from ...languages import detect_language
from ...llm.providers import LLMError
from ...schemas import ChatRequest, ChatResponse

router = APIRouter(tags=["chat"])


@router.post("/chat", response_model=ChatResponse)
def chat(req: ChatRequest):
    detected = detect_language(req.query) if req.auto_detect_language else req.language
    # If the user typed in an Indian language but didn't pick a target, answer in kind.
    target = req.language
    if req.auto_detect_language and req.language == "en" and detected != "en":
        target = detected

    state = GraphState(
        query=req.query,
        role=req.role,
        language=target,
        detected_language=detected,
        level=req.level,
    )
    try:
        run_workflow(state)
    except LLMError as exc:
        # Provider failed (rate limit, bad key, deprecated model...) — return a
        # clean 503 the frontend can show, instead of an opaque 500.
        logger.error(f"Chat workflow LLM error: {exc}")
        raise HTTPException(status_code=503, detail=str(exc)) from exc
    except Exception as exc:  # pragma: no cover - last-resort guard
        logger.exception("Unexpected chat workflow failure")
        raise HTTPException(
            status_code=500, detail=f"Internal error while generating a response: {exc}"
        ) from exc

    if not (state.final_response or state.answer):
        raise HTTPException(
            status_code=503,
            detail="The tutor could not generate a response right now. Please try again.",
        )

    return ChatResponse(
        response=state.final_response or state.answer,
        intent=state.intent,
        detected_language=detected,
        language=target,
        quiz=state.quiz,
        quality=state.quality,
        sources=state.sources,
        trace=state.trace,
    )
