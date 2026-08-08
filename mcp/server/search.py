from __future__ import annotations

from functools import lru_cache
from typing import Any

from server.db import connection


@lru_cache(maxsize=1)
def model():
    from sentence_transformers import SentenceTransformer
    return SentenceTransformer("sentence-transformers/all-MiniLM-L6-v2")


def semantic_search(query: str, top_k: int = 5) -> list[dict[str, Any]]:
    if not query or not query.strip():
        raise ValueError("query cannot be empty")
    top_k = min(max(int(top_k), 1), 20)
    vector = model().encode([query.strip()], normalize_embeddings=True)[0].tolist()
    literal = "[" + ",".join(f"{v:.8f}" for v in vector) + "]"
    with connection() as conn, conn.cursor() as cur:
        cur.execute(
            """
            SELECT document_id,taxon_key,scientific_name,title,body,source,source_url,
                   1-(embedding <=> %s::vector) AS similarity
            FROM biotaflux.knowledge_documents
            WHERE embedding IS NOT NULL
            ORDER BY embedding <=> %s::vector
            LIMIT %s
            """,
            (literal, literal, top_k),
        )
        return list(cur.fetchall())
