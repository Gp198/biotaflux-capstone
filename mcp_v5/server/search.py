from __future__ import annotations

import os
from functools import lru_cache
from typing import Any

from server.db import cursor, fetchall_dict


EMBEDDING_MODEL = os.getenv(
    "BIOTAFLUX_EMBEDDING_MODEL",
    "sentence-transformers/all-MiniLM-L6-v2",
)
EXPECTED_DIMENSIONS = 384


@lru_cache(maxsize=1)
def model():
    from sentence_transformers import SentenceTransformer

    loaded = SentenceTransformer(EMBEDDING_MODEL, device="cpu")
    dimensions = loaded.get_sentence_embedding_dimension()
    if dimensions != EXPECTED_DIMENSIONS:
        raise RuntimeError(
            f"Embedding dimension mismatch: expected {EXPECTED_DIMENSIONS}, got {dimensions}."
        )
    return loaded




def warm_model() -> dict[str, Any]:
    """Preload the sentence-transformer so the first semantic tool call is fast."""
    loaded = model()
    return {
        "model": EMBEDDING_MODEL,
        "dimensions": loaded.get_sentence_embedding_dimension(),
        "ready": True,
    }

def _vector_literal(vector) -> str:
    return "[" + ",".join(f"{float(v):.8f}" for v in vector) + "]"


def semantic_search(query: str, top_k: int = 5) -> list[dict[str, Any]]:
    """Search the Stage 06 VECTOR(384) semantic evidence corpus."""
    if not query or not query.strip():
        raise ValueError("query cannot be empty")

    top_k = min(max(int(top_k), 1), 20)
    vector = model().encode(
        [query.strip()],
        normalize_embeddings=True,
        convert_to_numpy=True,
        show_progress_bar=False,
    )[0]

    if len(vector) != EXPECTED_DIMENSIONS:
        raise RuntimeError(f"Query embedding must contain {EXPECTED_DIMENSIONS} values.")

    literal = _vector_literal(vector)

    with cursor() as (_, cur):
        cur.execute(
            """
            SELECT
                document_id,
                taxon_key,
                scientific_name,
                title,
                body,
                source,
                source_url,
                model_name,
                1 - (embedding <=> %s::vector) AS similarity
            FROM biotaflux.knowledge_documents
            WHERE embedding IS NOT NULL
              AND source LIKE 'Wikimedia+BiotaFlux%%'
            ORDER BY embedding <=> %s::vector
            LIMIT %s
            """,
            (literal, literal, top_k),
        )
        return fetchall_dict(cur)
