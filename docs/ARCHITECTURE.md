# BiotaFlux Architecture

## Design principle

BiotaFlux separates **analytical biodiversity history** from **operational investigation state**.

- Delta/Unity Catalog keeps large occurrence history and Spark-derived aggregates.
- Lakebase keeps low-latency application state, evidence summaries, investigations, notes, watchlists, agent audit history and embeddings.
- A Databricks App provides the scientific command-center UI.
- A second Databricks App (`mcp-biotaflux`) exposes governed Streamable HTTP tools to a Supervisor Agent.

## Logical architecture

```text
                   ┌───────────────────────┐
                   │     External APIs     │
                   │ GBIF / Wikimedia /    │
                   │ Open-Meteo (optional) │
                   └──────────┬────────────┘
                              │
                              ▼
                    ┌──────────────────┐
                    │  Spark Pipeline   │
                    └──────────┬───────┘
                               │
              ┌────────────────┼────────────────┐
              ▼                ▼                ▼
        Bronze Delta      Silver Delta      Gold Delta
       raw occurrence     quality/grid      signals/features
       species context    dedupe/types      aggregates
              │                                  │
              └────────────────┬─────────────────┘
                               ▼
                          Lakebase
                   ┌───────────┴────────────┐
                   ▼                        ▼
            Operational tables        VECTOR(384)
                   │                        │
          ┌────────┴────────┐               │
          ▼                 ▼               │
   Databricks App      Custom MCP App ◄─────┘
   `biotaflux`         `mcp-biotaflux`
          │                 │
          │                 ▼
          │          Supervisor Agent
          │                 │
          └───────── Human review ─────────┘
```

## Spark Medallion flow

### Bronze
- Raw GBIF occurrence JSON.
- Raw Wikimedia species context.
- Source provenance and ingestion timestamp preserved.

### Silver
- Typed coordinates/dates.
- Deduplicated occurrence keys.
- Geospatial bounds validation.
- Derived one-degree grid cells.
- Quality fields retained.

### Gold
- Baseline centroid and record counts.
- Recent centroid and record counts.
- Novel recent grid-cell ratio.
- Haversine displacement.
- Evidence-quality feature.
- Bounded Surprise Score and severity.

## Operational Lakebase model

The high-volume occurrence history remains in Delta. Lakebase receives only the operational working set required by the UI and agent:

- species
- surprise_signals
- signal_evidence
- investigations
- investigation_notes
- watchlist
- knowledge_documents
- agent_actions
- sync_runs

## Agent design

A Supervisor Agent connects to `mcp-biotaflux`. The MCP server has explicit read/retrieval and write tools. Write tools use parameterized SQL and validated status values. The agent system prompt prevents unsupported ecological conclusions and forces evidence retrieval before current-state claims.
