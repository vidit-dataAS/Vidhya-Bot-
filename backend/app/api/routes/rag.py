"""RAG routes — ingest documents and run semantic search."""
from __future__ import annotations

from fastapi import APIRouter, File, UploadFile

from ...rag import get_rag, get_vector_store
from ...schemas import IngestRequest, IngestResponse, SearchResponse

router = APIRouter(prefix="/rag", tags=["rag"])


@router.post("/ingest", response_model=IngestResponse)
def ingest(req: IngestRequest):
    rag = get_rag()
    added = rag.ingest(req.text, {"source": req.source})
    return IngestResponse(chunks_added=added, total_documents=get_vector_store().count())


@router.post("/ingest-file", response_model=IngestResponse)
async def ingest_file(file: UploadFile = File(...)):
    raw = await file.read()
    text = raw.decode("utf-8", errors="ignore")
    rag = get_rag()
    added = rag.ingest(text, {"source": file.filename or "upload"})
    return IngestResponse(chunks_added=added, total_documents=get_vector_store().count())


@router.get("/search", response_model=SearchResponse)
def search(q: str, k: int = 4):
    docs = get_rag().retrieve(q, k=k)
    return SearchResponse(
        query=q,
        results=[
            {"text": d.text, "score": round(d.score, 3), "metadata": d.metadata}
            for d in docs
        ],
    )
