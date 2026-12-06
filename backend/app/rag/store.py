"""Vector store — persistent ChromaDB with real semantic embeddings."""
from __future__ import annotations

import uuid
from dataclasses import dataclass, field
from functools import lru_cache
from typing import Dict, List, Optional

from loguru import logger

from ..config import settings
from ..embeddings import get_embedder


@dataclass
class Document:
    text: str
    metadata: Dict[str, str] = field(default_factory=dict)
    id: str = field(default_factory=lambda: uuid.uuid4().hex)
    score: float = 0.0


class VectorStore:
    def add(self, docs: List[Document]) -> int:
        raise NotImplementedError

    def upsert(self, docs: List[Document]) -> int:
        """Add docs, replacing any existing docs with the same id (idempotent)."""
        raise NotImplementedError

    def search(self, query: str, k: int = 4) -> List[Document]:
        raise NotImplementedError

    def count(self) -> int:
        raise NotImplementedError


class ChromaVectorStore(VectorStore):
    """Persistent ChromaDB-backed store."""

    def __init__(self):
        import chromadb  # type: ignore

        self._embedder = get_embedder()
        client = chromadb.PersistentClient(path=settings.chroma_dir)
        # cosine space matches our L2-normalised embeddings (score = similarity).
        self._col = client.get_or_create_collection(
            "vidhya", metadata={"hnsw:space": "cosine"}
        )

    def add(self, docs: List[Document]) -> int:
        self._col.add(
            ids=[d.id for d in docs],
            documents=[d.text for d in docs],
            embeddings=self._embedder.embed([d.text for d in docs]),
            metadatas=[d.metadata or {"source": "user"} for d in docs],
        )
        return len(docs)

    def upsert(self, docs: List[Document]) -> int:
        # Chroma upsert replaces rows with matching ids — idempotent re-ingestion.
        self._col.upsert(
            ids=[d.id for d in docs],
            documents=[d.text for d in docs],
            embeddings=self._embedder.embed([d.text for d in docs]),
            metadatas=[d.metadata or {"source": "user"} for d in docs],
        )
        return len(docs)

    def search(self, query: str, k: int = 4) -> List[Document]:
        res = self._col.query(
            query_embeddings=[self._embedder.embed_one(query)], n_results=k
        )
        out: List[Document] = []
        for i, text in enumerate(res.get("documents", [[]])[0]):
            meta = res.get("metadatas", [[{}]])[0][i]
            dist = res.get("distances", [[0]])[0][i]
            out.append(Document(text=text, metadata=meta, score=1 - dist))
        return out

    def count(self) -> int:
        return self._col.count()


@lru_cache
def get_vector_store() -> VectorStore:
    backend = settings.vector_backend.lower()
    if backend == "chroma":
        try:
            return ChromaVectorStore()
        except Exception as exc:
            raise RuntimeError(
                f"VECTOR_BACKEND=chroma failed to initialise ({exc}). "
                f"Install it with `pip install chromadb`."
            ) from exc
    raise RuntimeError(
        f"Unknown VECTOR_BACKEND '{backend}'. Use 'chroma'."
    )
