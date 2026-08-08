# Spark Pipeline

Recommended execution order:

1. `01_ingest_gbif.py` — third-party GBIF ingestion to Bronze Delta.
2. `02_ingest_species_context.py` — unstructured Wikimedia context.
3. `03_silver_occurrences.py` — quality normalization and deduplication.
4. `04_gold_surprise_signals.py` — transparent Spark feature engineering and scoring.
5. `05_publish_to_lakebase.py` — operational signal/evidence state.
6. `06_build_semantic_evidence.py` — 384-dim embeddings to Lakebase vector search.
7. `07_optional_climate_context.py` — Open-Meteo contextual enrichment.

All core analytical transformations are executed with Spark DataFrames / Delta tables.
