# Databricks notebook source
# MAGIC %md
# MAGIC # BiotaFlux · 05 · Publish Gold signals to Lakebase
# MAGIC Operational state belongs in Lakebase; high-volume occurrence history remains in Delta.

# COMMAND ----------
import os
import sys

repo_root = os.getenv("BIOTAFLUX_REPO_ROOT")
if repo_root and repo_root not in sys.path:
    sys.path.insert(0, repo_root)

from common.config import settings
from common.db import connection

catalog = settings.catalog
schema = settings.schema
gold_schema = f"{schema}_gold"
silver_schema = f"{schema}_silver"

gold_rows = [r.asDict(recursive=True) for r in spark.table(f"{catalog}.{gold_schema}.surprise_signals").collect()]
context_rows = [r.asDict(recursive=True) for r in spark.table(f"{catalog}.{schema}_bronze.species_context").collect()]
recent_rows = [r.asDict(recursive=True) for r in spark.table(f"{catalog}.{silver_schema}.occurrences").where("analysis_window='recent'").collect()]

with connection() as conn, conn.cursor() as cur:
    for sp in context_rows:
        cur.execute(
            """
            INSERT INTO biotaflux.species(
              taxon_key, scientific_name, common_name, kingdom, phylum, class_name, family,
              description, wikipedia_extract, page_url, thumbnail_url, updated_at
            ) VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,now())
            ON CONFLICT (taxon_key) DO UPDATE SET
              scientific_name=EXCLUDED.scientific_name,
              common_name=COALESCE(EXCLUDED.common_name,biotaflux.species.common_name),
              kingdom=EXCLUDED.kingdom,phylum=EXCLUDED.phylum,class_name=EXCLUDED.class_name,family=EXCLUDED.family,
              description=EXCLUDED.description,
              wikipedia_extract=EXCLUDED.wikipedia_extract,
              page_url=EXCLUDED.page_url,
              thumbnail_url=EXCLUDED.thumbnail_url,
              updated_at=now()
            """,
            (sp["taxon_key"], sp["scientific_name"], sp.get("common_name"), sp.get("kingdom"), sp.get("phylum"),
             sp.get("class_name"), sp.get("family"), sp.get("description"), sp.get("extract"), sp.get("page_url"), sp.get("thumbnail_url")),
        )

    for s in gold_rows:
        cur.execute(
            """
            INSERT INTO biotaflux.surprise_signals(
              signal_id,taxon_key,scientific_name,common_name,surprise_score,severity,
              baseline_latitude,baseline_longitude,recent_latitude,recent_longitude,distance_km,
              baseline_count,recent_count,novel_cell_ratio,evidence_quality,latest_event_date,country_code,status,updated_at
            ) VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,'new',now())
            ON CONFLICT (signal_id) DO UPDATE SET
              scientific_name=EXCLUDED.scientific_name,
              common_name=COALESCE(EXCLUDED.common_name,biotaflux.surprise_signals.common_name),
              surprise_score=EXCLUDED.surprise_score,severity=EXCLUDED.severity,
              baseline_latitude=EXCLUDED.baseline_latitude,baseline_longitude=EXCLUDED.baseline_longitude,
              recent_latitude=EXCLUDED.recent_latitude,recent_longitude=EXCLUDED.recent_longitude,
              distance_km=EXCLUDED.distance_km,baseline_count=EXCLUDED.baseline_count,recent_count=EXCLUDED.recent_count,
              novel_cell_ratio=EXCLUDED.novel_cell_ratio,evidence_quality=EXCLUDED.evidence_quality,
              latest_event_date=EXCLUDED.latest_event_date,country_code=EXCLUDED.country_code,updated_at=now()
            """,
            tuple(s.get(k) for k in [
                "signal_id","taxon_key","scientific_name","common_name","surprise_score","severity",
                "baseline_latitude","baseline_longitude","recent_latitude","recent_longitude","distance_km",
                "baseline_count","recent_count","novel_cell_ratio","evidence_quality","latest_event_date","country_code"
            ]),
        )

    signal_by_taxon = {s["taxon_key"]: s["signal_id"] for s in gold_rows}
    for r in recent_rows:
        signal_id = signal_by_taxon.get(r["taxon_key"])
        if not signal_id:
            continue
        cur.execute(
            """
            INSERT INTO biotaflux.signal_evidence(
              signal_id, occurrence_key, event_date, latitude, longitude, locality, basis_of_record,
              occurrence_url, source, coordinate_uncertainty_m
            ) VALUES (%s,%s,%s,%s,%s,%s,%s,%s,'GBIF',%s)
            ON CONFLICT (signal_id, occurrence_key) DO NOTHING
            """,
            (signal_id, r["occurrence_key"], r.get("event_date"), r.get("latitude"), r.get("longitude"),
             r.get("locality"), r.get("basis_of_record"), r.get("occurrence_url"), r.get("coordinate_uncertainty_m")),
        )
    conn.commit()

print(f"Published {len(gold_rows)} signals and {len(recent_rows)} recent evidence rows to Lakebase.")
