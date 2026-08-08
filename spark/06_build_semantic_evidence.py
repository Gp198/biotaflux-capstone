# Databricks notebook source
# MAGIC %md
# MAGIC # BiotaFlux · 06 · Semantic Evidence / RAG
# MAGIC Embed unstructured species context and signal narratives with all-MiniLM-L6-v2 (384 dimensions), then store vectors in Lakebase.

# COMMAND ----------
import os
import sys

repo_root = os.getenv("BIOTAFLUX_REPO_ROOT")
if repo_root and repo_root not in sys.path:
    sys.path.insert(0, repo_root)

from common.config import settings
from common.db import connection
from common.embedding import embed_texts

catalog = settings.catalog
schema = settings.schema
contexts = [r.asDict(recursive=True) for r in spark.table(f"{catalog}.{schema}_bronze.species_context").collect()]
signals = {r["taxon_key"]: r.asDict(recursive=True) for r in spark.table(f"{catalog}.{schema}_gold.surprise_signals").collect()}

docs = []
for ctx in contexts:
    signal = signals.get(ctx["taxon_key"], {})
    narrative = (
        f"Species: {ctx['scientific_name']}. {ctx.get('description') or ''}\n"
        f"Reference context: {ctx.get('extract') or ''}\n"
        f"BiotaFlux signal context: surprise score {signal.get('surprise_score', 'n/a')}; "
        f"distance from observed baseline centroid {signal.get('distance_km', 'n/a')} km; "
        f"recent evidence count {signal.get('recent_count', 'n/a')}. "
        "A BiotaFlux signal is observational surprise and must not be interpreted as causal proof."
    )
    docs.append({
        "taxon_key": ctx["taxon_key"],
        "scientific_name": ctx["scientific_name"],
        "title": ctx.get("title") or ctx["scientific_name"],
        "body": narrative,
        "source_url": ctx.get("page_url"),
        "source": "Wikimedia+BiotaFlux",
    })

vectors = embed_texts([d["body"] for d in docs])
with connection() as conn, conn.cursor() as cur:
    for doc, vec in zip(docs, vectors):
        vector_literal = "[" + ",".join(f"{v:.8f}" for v in vec) + "]"
        cur.execute(
            """
            INSERT INTO biotaflux.knowledge_documents(taxon_key,scientific_name,title,body,source,source_url,embedding,model_name,updated_at)
            VALUES (%s,%s,%s,%s,%s,%s,%s::vector,%s,now())
            ON CONFLICT (taxon_key, source) DO UPDATE SET
              scientific_name=EXCLUDED.scientific_name,title=EXCLUDED.title,body=EXCLUDED.body,
              source_url=EXCLUDED.source_url,embedding=EXCLUDED.embedding,model_name=EXCLUDED.model_name,updated_at=now()
            """,
            (doc["taxon_key"], doc["scientific_name"], doc["title"], doc["body"], doc["source"], doc["source_url"], vector_literal, settings.embedding_model),
        )
    conn.commit()

print(f"Embedded and published {len(docs)} knowledge documents using {settings.embedding_model}.")
