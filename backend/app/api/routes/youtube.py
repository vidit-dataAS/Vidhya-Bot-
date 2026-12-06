"""YouTube routes — fetch a transcript and summarise it via the agent pipeline."""
from __future__ import annotations

from fastapi import APIRouter, HTTPException, status

from ...agents import QualityAgent, TranslationAgent, YouTubeSummaryAgent
from ...db import knowledge
from ...graph.state import GraphState
from ...languages import is_supported
from ...rag import get_rag
from ...schemas import YouTubeSummarizeRequest, YouTubeSummarizeResponse
from ...youtube import TranscriptError, extract_video_id, fetch_title, fetch_transcript

router = APIRouter(prefix="/youtube", tags=["youtube"])

_yt = YouTubeSummaryAgent()
_quality = QualityAgent()
_translation = TranslationAgent()


@router.post("/summarize", response_model=YouTubeSummarizeResponse)
def summarize(req: YouTubeSummarizeRequest):
    title: str | None = None
    video_id: str | None = None
    transcript_language: str | None = None

    # 1. Obtain transcript text — either provided directly or fetched from URL.
    if req.transcript:
        transcript = req.transcript.strip()
        video_id = extract_video_id(req.url) if req.url else None
    elif req.url:
        try:
            result = fetch_transcript(req.url)
        except TranscriptError as exc:
            raise HTTPException(status.HTTP_422_UNPROCESSABLE_ENTITY, str(exc))
        transcript = result.text
        video_id = result.video_id
        transcript_language = result.language
        title = fetch_title(req.url)
    else:
        raise HTTPException(
            status.HTTP_400_BAD_REQUEST, "Provide either 'url' or 'transcript'."
        )

    target = req.language if is_supported(req.language) else "en"

    # 2. Run the summary through the agent pipeline (summary -> quality -> translate).
    state = GraphState(
        query=f"Summarize YouTube video: {title or video_id or 'video'}",
        language=target,
        level=req.level,
    )
    state.research_notes = transcript
    state.video_title = title or ""

    _yt.run(state)
    _quality.run(state)
    _translation.run(state)

    summary_text = state.final_response or state.answer

    # 3. Optionally ingest into the knowledge base so users can ask follow-ups in
    #    chat. We index BOTH the clean generated summary (best for retrieval — it
    #    is structured and noise-free) AND the raw transcript (for detail). The
    #    summary is what the Tutor most often answers from.
    ingested = 0
    if req.ingest:
        rag = get_rag()
        label = title or (f"video {video_id}" if video_id else "summarized video")
        # 3a. the summary — "whatever the summarizer produced" — kept in knowledge.
        summary_doc = f"youtube-summary:{video_id}" if video_id else None
        ingested += rag.ingest(
            f"Summary of the video '{label}':\n\n{summary_text}",
            {"source": f"youtube-summary:{video_id or label}", "title": label},
            doc_id=summary_doc,
        )
        # 3b. the raw transcript for finer-grained follow-ups.
        source = f"youtube:{video_id}" if video_id else "youtube-transcript"
        ingested += rag.ingest(
            transcript, {"source": source, "title": title or ""},
            doc_id=source if video_id else None,
        )

    # 4. Persist to the knowledge DB so the project "remembers" this video across
    #    restarts (and can re-seed RAG on boot).
    try:
        knowledge.save_summary(
            video_id=video_id,
            url=req.url,
            title=title,
            language=target,
            summary=summary_text,
            transcript=transcript,
        )
    except Exception as exc:  # never fail the request just because logging failed
        from loguru import logger
        logger.warning(f"Could not persist YouTube knowledge: {exc}")

    return YouTubeSummarizeResponse(
        summary=summary_text,
        title=title,
        video_id=video_id,
        language=target,
        transcript_language=transcript_language,
        transcript_chars=len(transcript),
        ingested_chunks=ingested,
        quality=state.quality,
        trace=state.trace,
    )


@router.get("/history")
def history(limit: int = 50):
    """Previously summarised videos the project remembers."""
    return knowledge.list_summaries(limit=limit)
