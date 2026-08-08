# BiotaFlux Deployment Guide

## 1. Create Lakebase

Create a Lakebase Autoscaling project and keep the default `databricks_postgres` database. The core schema uses standard pgvector (`VECTOR(384)`) and an HNSW cosine index. If **Lakebase Search** is available in your workspace, you can optionally run `sql/01b_optional_lakebase_search.sql` for a `lakebase_ann` index.

## 2. Create both Databricks Apps before database roles

Create:

- `biotaflux` — custom Databricks App for the Streamlit frontend.
- `mcp-biotaflux` — custom/MCP Databricks App for Agent tools.

For each App, open **Environment** and copy its `DATABRICKS_CLIENT_ID`.

## 3. Configure Lakebase OAuth roles

In Lakebase SQL Editor run `sql/01_lakebase_schema.sql`.

For each App service principal, copy `sql/02_grants_template.sql`, replace `<DATABRICKS_CLIENT_ID>`, and run it.

The Databricks Apps/Lakebase OAuth pattern uses the App service principal as the Postgres role and generates short-lived database credentials at runtime; no database password is committed to the project.

## 4. Configure App environment variables

From Lakebase **Connect → Parameters only**, obtain:

- `PGHOST`
- `PGDATABASE=databricks_postgres`
- `PGPORT=5432`
- `PGSSLMODE=require`
- endpoint resource name for `ENDPOINT_NAME`

For each App, set `PGUSER` to that App's own `DATABRICKS_CLIENT_ID`.

## 5. Upload the repository

Upload/sync the project to a Databricks workspace folder or Git folder.

If using Databricks CLI:

```bash
databricks sync . /Workspace/Users/<you>/biotaflux-capstone
```

## 6. Run the Spark pipeline

Install cluster/notebook dependencies as required:

```python
%pip install requests sentence-transformers psycopg[binary,pool] databricks-sdk>=0.81.0
```

Run in order:

1. `spark/01_ingest_gbif.py`
2. `spark/02_ingest_species_context.py`
3. `spark/03_silver_occurrences.py`
4. `spark/04_gold_surprise_signals.py`
5. `spark/05_publish_to_lakebase.py`
6. `spark/06_build_semantic_evidence.py`
7. optional `spark/07_optional_climate_context.py`

Or adapt/use the provided `databricks.yml` job.

## 7. Deploy UI App

Deploy the **repository root** to the App named `biotaflux`. Root `app.yaml` starts Streamlit on port 8000.

Validate that the sidebar reports **LIVE LAKEBASE**, not DEMO FALLBACK.

## 8. Deploy MCP App

Deploy the **`mcp/` folder** as the source of the App named `mcp-biotaflux`.

Validate:

```text
https://<mcp-app-url>/health
```

Expected JSON includes:

```json
{"status":"ok","service":"biotaflux-mcp","transport":"streamable-http","mcp_path":"/mcp"}
```

The MCP protocol endpoint is:

```text
https://<mcp-app-url>/mcp
```

A browser may not render `/mcp` directly because it is an MCP Streamable HTTP endpoint.

## 9. Configure Supervisor Agent

Create a Supervisor Agent named `BiotaFlux Evidence Analyst` and add the `mcp-biotaflux` App as a custom MCP tool.

Paste the complete content of `mcp/agent/system_prompt.txt` into Agent instructions.

Ensure your user has `CAN_USE` on the MCP App.

## 10. Run validation SQL

Execute `sql/03_validation_queries.sql` and save screenshots proving:

- signal rows;
- vector documents and 384 dimensions;
- vector index;
- investigation rows;
- agent action logs.

## 11. Capture submission evidence

Use `submission/SUBMISSION_CHECKLIST.md`. Capture actual code files as source artifacts, not only screenshots.
