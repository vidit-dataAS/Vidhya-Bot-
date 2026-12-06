"""Text embeddings — real semantic vectors via sentence-transformers.

Online-only: there is no hashing/mock embedder. If the model cannot be loaded
the app fails loudly with install instructions instead of degrading silently.
"""
from __future__ import annotations

from functools import lru_cache
from typing import List

from ..config import settings


class Embedder:
    name = "base"
    dim = 0

    def embed(self, texts: List[str]) -> List[List[float]]:
        raise NotImplementedError

    def embed_one(self, text: str) -> List[float]:
        return self.embed([text])[0]


class SentenceTransformerEmbedder(Embedder):
    name = "sentence-transformers"

    def __init__(self):
        from sentence_transformers import SentenceTransformer  # type: ignore

        self._model = SentenceTransformer(settings.embeddings_model)
        # method was renamed across sentence-transformers versions
        get_dim = getattr(self._model, "get_embedding_dimension", None) or \
            self._model.get_sentence_embedding_dimension
        self.dim = get_dim()

    def embed(self, texts: List[str]) -> List[List[float]]:
        return self._model.encode(texts, normalize_embeddings=True).tolist()


@lru_cache
def get_embedder() -> Embedder:
    provider = settings.embeddings_provider.lower()
    if provider == "sentence-transformers":
        try:
            return SentenceTransformerEmbedder()
        except Exception as exc:
            raise RuntimeError(
                f"EMBEDDINGS_PROVIDER=sentence-transformers failed to load ({exc}). "
                f"Install it with `pip install sentence-transformers`."
            ) from exc
    raise RuntimeError(
        f"Unknown EMBEDDINGS_PROVIDER '{provider}'. Use 'sentence-transformers'."
    )
