# BiotaFlux MCP — deployment

## 1. Create the Databricks App
Create a Databricks App named exactly (or similarly) `mcp-biotaflux`. The `mcp-` prefix is important for MCP discoverability in AI Playground.

## 2. Get the App service-principal ID
Open **Apps → mcp-biotaflux → Environment** and copy `DATABRICKS_CLIENT_ID`.

## 3. Create the Lakebase OAuth role
Open Lakebase SQL Editor, replace `<MCP_DATABRICKS_CLIENT_ID>` in `GRANTS_TEMPLATE.sql`, and run it.

## 4. Deploy this folder
Deploy the folder containing `app.yaml`, `requirements.txt`, `server/`, and `agent/` as the source for `mcp-biotaflux`.

`PGUSER` does not need to be hardcoded. At runtime, `server/db.py` uses the App's injected `DATABRICKS_CLIENT_ID` as the Lakebase OAuth role.

## 5. Validate
Open:

- `https://<app-url>/health`
- MCP protocol endpoint: `https://<app-url>/mcp`

A healthy `/health` response should report `status=ok`, `transport=streamable-http`, and `database.ok=true`.

## 6. Connect the Supervisor Agent
Register/select the `mcp-biotaflux` App as an MCP tool source and paste `agent/system_prompt.txt` into the Supervisor instructions.

Recommended tests:
1. `List all current BiotaFlux signals, ranked by Surprise Score.`
2. `Search semantic evidence for northward range expansion.`
3. `Show the occurrence evidence behind <signal_id>.`
4. `Create an investigation for <signal_id> because the spatial novelty requires human review.`
5. `Add the species to the watchlist with a note that sampling bias must be checked.`

The last two should create real Lakebase writes and corresponding rows in `biotaflux.agent_actions`.
