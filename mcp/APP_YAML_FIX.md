# BiotaFlux MCP app.yaml deployment fix

This package intentionally uses a minimal Databricks Apps manifest:

```yaml
command: ['python', '-m', 'server.main']
```

The `mcp-biotaflux` Databricks App already has a Lakebase database resource attached. Databricks injects the standard PostgreSQL connection variables for the first database resource (`PGHOST`, `PGDATABASE`, `PGPORT`, `PGSSLMODE`, `PGUSER`).

`server/db.py` defaults `ENDPOINT_NAME` to the BiotaFlux production endpoint and still allows an environment-variable override. No database password is stored.
