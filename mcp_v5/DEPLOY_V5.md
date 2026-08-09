# BiotaFlux MCP V5

This build adds an explicit deployment marker to `/health` and `/ready`.

Expected `/health` includes:

```json
{"status":"ok","service":"biotaflux-mcp","build":"v5-pg8000-ready",...}
```

Expected `/ready` validates OAuth + Lakebase + embedding model.

The source folder selected by Databricks Apps must contain `app.yaml` directly at its root.
