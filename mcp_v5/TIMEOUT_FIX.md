# Playground 55-second timeout fix

The Playground trace showed that the LLM selected `list_surprise_signals` correctly, but the MCP invocation reached the 55-second client deadline.

V4 removes synchronous audit logging from the tool-response critical path. Previously each tool opened one Lakebase connection for the business query and a second connection for `agent_actions` before returning. Audit writes are now best-effort background tasks.

V4 also:

- warms Lakebase and the SentenceTransformer model after app startup;
- adds `/ready` for deep OAuth/Lakebase/vector readiness;
- logs OAuth/connection timings to App logs;
- bounds `PGCONNECT_TIMEOUT` to 15 seconds by default;
- keeps `/health` lightweight.

After deploy, open `/ready` once before Playground testing. The expected result is `status: ready`, database counts, embedding model dimensions 384, and latency metrics.
