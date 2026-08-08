# BiotaFlux MCP Server

Deploy this folder as a separate Databricks App named `mcp-biotaflux`. The server exposes Streamable HTTP at `/mcp` and a diagnostic endpoint at `/health`.

It contains three read/retrieval tools and five real Lakebase write tools. Raw external HTTP is not performed inside MCP tools; ingestion is handled by the Spark pipeline. The agent acts only on curated BiotaFlux state/evidence.

Use `agent/system_prompt.txt` as the Supervisor Agent instructions and connect the `mcp-biotaflux` Databricks App as a custom MCP tool.
