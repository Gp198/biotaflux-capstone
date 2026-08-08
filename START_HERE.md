# START HERE — BiotaFlux

This repository is already structured as a complete capstone implementation. Do **not** start by changing the UI. Deploy the data and operational layers first so the final screenshots show live evidence rather than the built-in demo fallback.

## Build order

1. **Lakebase**
   - Create an Autoscaling project.
   - Run `sql/01_lakebase_schema.sql`.
   - Optional: enable Lakebase Search and run `sql/01b_optional_lakebase_search.sql`.

2. **Apps**
   - Create `biotaflux` (custom app).
   - Create `mcp-biotaflux` (custom/MCP app).
   - Copy both `DATABRICKS_CLIENT_ID` values.
   - Run `sql/02_grants_template.sql` once for each ID.

3. **Spark pipeline**
   - Run `spark/01_ingest_gbif.py` through `spark/06_build_semantic_evidence.py` in order.
   - Run `spark/07_optional_climate_context.py` only after the core pipeline works.

4. **UI App**
   - Deploy the repository root to `biotaflux`.
   - Configure the Lakebase PG/ENDPOINT environment values.
   - Confirm the sidebar says `LIVE LAKEBASE`.

5. **MCP App**
   - Deploy the `mcp/` folder to `mcp-biotaflux`.
   - Configure its own Lakebase service-principal connection.
   - Validate `/health`.

6. **Supervisor Agent**
   - Create `BiotaFlux Evidence Analyst`.
   - Add the custom MCP App.
   - Paste `mcp/agent/system_prompt.txt`.
   - Use `mcp/agent/DEMO_QUESTIONS.md`.

7. **Submission evidence**
   - Follow `submission/SUBMISSION_CHECKLIST.md`.
   - Include actual source files/repository link, not screenshots alone.

## What makes this capstone distinctive

BiotaFlux does not just “chat with biodiversity data.” It creates an operational investigation loop:

**Detect → Retrieve → Explain → Investigate → Persist → Review**

The Agent can retrieve semantically relevant evidence, inspect occurrence records, create investigations, add notes, change workflow state and persist monitoring intent in Lakebase.
