# Capstone Requirements Traceability

Official assignment: https://github.com/EcZachly/databricks-ai-bootcamp-capstone

| Requirement | Direct project evidence | Screenshot to capture |
|---|---|---|
| Spark pipeline | `spark/01_ingest_gbif.py` through `spark/06_build_semantic_evidence.py` | Databricks job DAG + successful task runs |
| Third-party API | `common/gbif_client.py`, `common/wikimedia_client.py`, optional Open-Meteo client | Bronze tables and source fields |
| Unstructured processing | Wikimedia extracts + `06_build_semantic_evidence.py` | knowledge_documents rows + 384 vector dimensions |
| Databricks App frontend | root `app.yaml`, `app/app.py` | Observatory, map, Investigation Lab |
| AI agent retrieval | `search_species_knowledge`, `list_surprise_signals`, `get_signal_evidence` | Supervisor Agent tool-call traces |
| AI agent write actions | five MCP write tools | Before/after Lakebase row plus agent tool-call trace |

## Minimum demonstration path

1. Show Spark job completion.
2. Show app running with live Lakebase status.
3. Show at least one semantic retrieval query.
4. Show at least one structured signal query.
5. Ask Agent to create an investigation.
6. Verify the new row in Lakebase.
7. Ask Agent to add a note or watchlist item.
8. Verify the additional write.

This makes the rubric evidence explicit and avoids relying only on screenshots of final answers.
