"""RAG pipeline: ingest documents, chunk, embed, retrieve, build context."""
from __future__ import annotations

import re
from functools import lru_cache
from typing import Dict, List

from .store import Document, get_vector_store


def chunk_text(text: str, size: int = 600, overlap: int = 80) -> List[str]:
    """Split text into overlapping word-based chunks."""
    words = text.split()
    if not words:
        return []
    chunks, start = [], 0
    while start < len(words):
        end = min(start + size, len(words))
        chunks.append(" ".join(words[start:end]))
        if end == len(words):
            break
        start = end - overlap
    return chunks


class RAGPipeline:
    def __init__(self):
        self.store = get_vector_store()

    def ingest(self, text: str, metadata: Dict[str, str] | None = None,
               *, doc_id: str | None = None) -> int:
        """Chunk + embed text into the store.

        When `doc_id` is given, chunks get deterministic ids (`{doc_id}:chunk:N`)
        and are upserted — so re-ingesting the same source is idempotent and
        never creates duplicates. Without it, each chunk gets a random id.
        """
        metadata = metadata or {}
        chunks = chunk_text(text)
        if doc_id:
            docs = [Document(text=c, metadata={**metadata, "chunk": str(i)},
                             id=f"{doc_id}:chunk:{i}")
                    for i, c in enumerate(chunks)]
            return self.store.upsert(docs)
        docs = [Document(text=c, metadata={**metadata, "chunk": str(i)})
                for i, c in enumerate(chunks)]
        return self.store.add(docs)

    def ingest_documents(self, items: List[Dict[str, str]]) -> int:
        total = 0
        for item in items:
            total += self.ingest(item["text"], {"source": item.get("source", "user")})
        return total

    def retrieve(self, query: str, k: int = 4) -> List[Document]:
        return self.store.search(query, k=k)

    def build_context(self, query: str, k: int = 4) -> tuple[str, List[Document]]:
        docs = self.retrieve(query, k=k)
        if not docs:
            return "", []
        blocks = []
        for i, d in enumerate(docs, 1):
            src = d.metadata.get("source", "kb")
            blocks.append(f"[{i}] (source: {src})\n{d.text}")
        return "\n\n".join(blocks), docs


@lru_cache
def get_rag() -> RAGPipeline:
    return RAGPipeline()
