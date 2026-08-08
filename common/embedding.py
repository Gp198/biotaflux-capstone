from __future__ import annotations

from functools import lru_cache
from typing import Iterable


@lru_cache(maxsize=1)
def _model():
    from sentence_transformers import SentenceTransformer
    return SentenceTransformer("sentence-transformers/all-MiniLM-L6-v2")


def embed_texts(texts: Iterable[str]) -> list[list[float]]:
    values = [str(t or "").strip() for t in texts]
    vectors = _model().encode(values, normalize_embeddings=True)
    return [row.tolist() for row in vectors]


def embed_query(text: str) -> list[float]:
    return embed_texts([text])[0]
