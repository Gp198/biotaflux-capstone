# BiotaFlux Submission Checklist

## Source artifacts
- [ ] Repository/branch URL.
- [ ] Full Spark pipeline source.
- [ ] Databricks App source + `app.yaml` + `requirements.txt`.
- [ ] MCP server source + MCP `app.yaml` + requirements.
- [ ] Agent system prompt text.
- [ ] Lakebase schema SQL.
- [ ] README and architecture documentation.

## Runtime evidence
- [ ] Databricks Spark job: all required tasks succeeded.
- [ ] Bronze/Silver/Gold tables visible.
- [ ] Live `biotaflux` App running.
- [ ] UI explicitly shows LIVE LAKEBASE.
- [ ] `mcp-biotaflux` App Running/Active.
- [ ] `/health` returns streamable-http.
- [ ] Supervisor Agent shows the custom MCP tool.
- [ ] Semantic search tool call + answer.
- [ ] Structured signal retrieval tool call + answer.
- [ ] Create-investigation write tool call + answer.
- [ ] Lakebase investigation row proving persistence.
- [ ] Second write (note or watchlist) + persisted row.
- [ ] Error-handling demo for invalid signal/investigation ID.

## Scientific integrity evidence
- [ ] Pipeline & Trust page screenshot.
- [ ] Agent response distinguishes observation from hypothesis.
- [ ] No claim that Surprise Score proves causality.

## Recommended filenames
- `01_spark_pipeline_success.png`
- `02_app_observatory_live.png`
- `03_range_shift_explorer.png`
- `04_species_intelligence.png`
- `05_mcp_health.png`
- `06_agent_semantic_retrieval.png`
- `07_agent_create_investigation.png`
- `08_lakebase_write_persistence.png`
- `09_agent_second_write.png`
- `10_responsible_ai_guardrail.png`
