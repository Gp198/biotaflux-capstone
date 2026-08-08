from __future__ import annotations

from typing import Any

from common.db import connection
from common.embedding import embed_query


def semantic_search(query: str, top_k: int = 5) -> list[dict[str, Any]]:
    if not query or not query.strip():
        raise ValueError("query cannot be empty")
    top_k = min(max(int(top_k), 1), 20)
    vector = embed_query(query.strip())
    literal = "[" + ",".join(f"{v:.8f}" for v in vector) + "]"
    with connection() as conn, conn.cursor() as cur:
        cur.execute(
            """
            SELECT document_id, taxon_key, scientific_name, title, body, source_url,
                   1 - (embedding <=> %s::vector) AS similarity
              FROM biotaflux.knowledge_documents
             WHERE embedding IS NOT NULL
             ORDER BY embedding <=> %s::vector
             LIMIT %s
            """,
            (literal, literal, top_k),
        )
        return list(cur.fetchall())
