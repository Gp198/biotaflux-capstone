# BiotaFlux
## AI Observatory for Emerging Biodiversity Shifts

**Detect when life begins to move beyond where history says it should be.**

BiotaFlux is an evidence-aware biodiversity intelligence platform built as a Databricks AI Bootcamp capstone. It processes species occurrence records at scale, establishes an observed historical baseline, surfaces unusual recent distribution signals, enriches them with unstructured ecological context, and gives an AI agent tools to retrieve evidence **and perform real operational writes** against Lakebase.

> **Scientific boundary:** a BiotaFlux Surprise Score is an observation-anomaly ranking. It is **not** a probability of a true range shift and must never be presented as proof of invasion, abundance change, or climate causation.

---

## Capstone requirement coverage

The official capstone requires every project to include a Spark pipeline, at least one third-party API, unstructured-data processing, a Databricks App frontend, and an AI agent with both retrieval and real write actions. BiotaFlux implements all five requirements explicitly.

| Official requirement | BiotaFlux implementation |
|---|---|
| **Spark data pipeline** | Seven Databricks/Spark stages: GBIF ingestion → Wikimedia context → Silver quality → Gold Surprise Signals → Lakebase publish → semantic embeddings → optional climate context |
| **Third-party API** | GBIF Occurrence/Species APIs; Wikimedia API; optional Open-Meteo historical climate context |
| **Unstructured data** | Wikipedia/Wikimedia species extracts + generated evidence narratives, embedded with `all-MiniLM-L6-v2` (384 dimensions) |
| **Databricks App frontend** | Premium Streamlit observatory: maps, arcs, signal ranking, Species Intelligence, Investigation Lab, Agent Console, trust/methodology |
| **AI agent that does stuff** | Databricks Supervisor Agent connected to `mcp-biotaflux`; 3 read/retrieval tools + 5 Lakebase write tools |

Official capstone: https://github.com/EcZachly/databricks-ai-bootcamp-capstone

---

## Product experience

The UI is intentionally designed as a scientific command center rather than a generic dashboard.

### Observatory
- Full-width product hero and evidence status.
- Live priority metrics.
- Dark geospatial map showing recent signals and arcs back to historical observed centroids.
- Ranked Surprise Signals.
- Explicit Responsible AI evidence discipline.

### Range Shift Explorer
- Surprise threshold, severity and species filters.
- Interactive signal map.
- Transparent feature ledger: displacement, record volume, evidence quality and workflow status.

### Species Intelligence
- Species-specific signal evidence.
- Baseline → recent map.
- Observation momentum.
- Occurrence-level evidence records.
- Watchlist action.

### Investigation Lab
- Human review board.
- Create an auditable investigation directly in Lakebase.
- Methodology checklist for taxonomic, coordinate, sampling and causal-review risks.

### Agent Console
- Demo prompts designed to prove retrieval **and** writes.
- MCP tool surface with read/write labels.
- Agent governance guardrails.

### Pipeline & Trust
- End-to-end pipeline lineage.
- Surprise Score methodology.
- Known limitations surfaced directly in the product.

---

## Architecture

```text
GBIF Species + Occurrence API            Wikimedia API              Open-Meteo (optional)
              │                               │                              │
              └──────────────┬────────────────┴───────────────┬──────────────┘
                             ▼                                ▼
                      Spark / Databricks
                             │
          ┌──────────────────┼────────────────────┐
          ▼                  ▼                    ▼
      Bronze Delta       Silver Delta          Gold Delta
      raw occurrence     quality + grid        Surprise Signals
      + text context     normalization         + aggregates
          │                                      │
          └──────────────────┬───────────────────┘
                             ▼
                         Lakebase
          species · signals · evidence · investigations
          notes · watchlist · agent_actions · vector docs
                    │                    │
                    ▼                    ▼
           Databricks App          mcp-biotaflux
              Streamlit           Streamable HTTP
                    │                    │
                    └──────────┬─────────┘
                               ▼
                       Supervisor Agent
                        Agent Bricks AI
```

Lakebase is deliberately used for **operational state**, while high-volume occurrence history remains in Delta. This cleanly separates analytical/lakehouse workloads from low-latency application and agent writes.

---

## Surprise Score

BiotaFlux ranks **observational surprise**, using a transparent bounded heuristic:

```text
45%  geographic displacement from observed baseline centroid
25%  recent grid-cell novelty relative to baseline observations
20%  recent evidence volume
10%  evidence quality
+ optional small climate-context modifier
```

Severity bands:

- `80-100`: exceptional
- `65-79.9`: high
- `45-64.9`: emerging
- `25-44.9`: watch
- `<25`: stable

The score is a triage mechanism. The Investigation Lab exists specifically because a high score can still be caused by sampling changes, coordinate error, taxonomic problems, platform adoption or other observation biases.

---

## External data sources

### GBIF
BiotaFlux uses the public GBIF Species and Occurrence APIs to resolve taxa and retrieve georeferenced occurrence records. The pipeline deduplicates by GBIF occurrence key and retains source/provenance fields.

- API docs: https://techdocs.gbif.org/en/openapi/

### Wikimedia
Wikimedia/MediaWiki is used for unstructured species text, descriptions, page URLs and optional thumbnails. This provides the semantic evidence corpus used by retrieval.

- API docs: https://www.mediawiki.org/wiki/API:REST_API

### Open-Meteo (optional context)
High-priority signals can be enriched with historical weather context. It is labelled `context_only` and is never treated as causal proof.

- Historical weather docs: https://open-meteo.com/en/docs/historical-weather-api

---

## Semantic retrieval / RAG

`06_build_semantic_evidence.py` creates evidence narratives from unstructured Wikimedia text and signal context, embeds them using:

```text
sentence-transformers/all-MiniLM-L6-v2
384 dimensions
normalized embeddings
```

Vectors are stored in Lakebase `VECTOR(384)` and queried using cosine distance. The core schema uses standard pgvector with an HNSW cosine index for maximum compatibility. If the Lakebase Search beta is enabled, `sql/01b_optional_lakebase_search.sql` shows how to add the storage-backed `lakebase_ann` index.

The MCP agent tool `search_species_knowledge()` performs semantic retrieval before the model answers evidence questions.

---

## Agent capabilities

### Read / retrieve
1. `search_species_knowledge(query, top_k)` — semantic evidence retrieval.
2. `list_surprise_signals(min_score, limit, status)` — ranked structured signals.
3. `get_signal_evidence(signal_id, limit)` — occurrence-level provenance.

### Real write actions
4. `create_investigation(signal_id, title, rationale)`.
5. `add_investigation_note(investigation_id, note, evidence_type)`.
6. `update_investigation_status(investigation_id, status)`.
7. `add_species_to_watchlist(taxon_key, scientific_name, note)`.
8. `resolve_signal(signal_id, resolution, reviewer_note)`.

Every tool call is also best-effort logged to `biotaflux.agent_actions` for audit evidence.

---

## Repository structure

```text
biotaflux-capstone/
├── app/                         # Databricks App / premium Streamlit UI
├── common/                      # API clients, domain logic, Lakebase access
├── spark/                       # 7-stage Spark pipeline
├── sql/                         # Lakebase schema, grants, validation
├── mcp/                         # Separate mcp-biotaflux Databricks App
│   ├── server/                  # FastMCP server + repository + semantic search
│   └── agent/                   # Supervisor system prompt + tool manifest
├── docs/                        # architecture, deployment, UX, Responsible AI
├── tests/                       # deterministic logic and rubric safety checks
├── submission/                  # final evidence checklist + demo script
├── app.yaml                     # UI Databricks App deployment
├── requirements.txt
└── databricks.yml               # optional Automation Bundle job definition
```

---

## Quick start

The complete guided deployment is in [`docs/DEPLOYMENT_GUIDE.md`](docs/DEPLOYMENT_GUIDE.md).

High-level order:

1. Create a Lakebase Autoscaling project. Enable Lakebase Search only if it is available/desired; the core project works with standard pgvector.
2. Create the UI Databricks App `biotaflux` and MCP App `mcp-biotaflux`.
3. Use each App's `DATABRICKS_CLIENT_ID` to create Lakebase OAuth roles.
4. Run `sql/01_lakebase_schema.sql`, then grants for both service principals.
5. Upload the repository to Databricks and run Spark stages `01 → 06`.
6. Deploy the root folder as the `biotaflux` Databricks App.
7. Deploy the `mcp/` folder as `mcp-biotaflux`.
8. Validate `https://<mcp-app>/health` and connect the MCP App to a Supervisor Agent.
9. Paste `mcp/agent/system_prompt.txt` into Supervisor Agent instructions.
10. Execute the demo in `docs/DEMO_SCRIPT.md` and capture submission screenshots.

---

## Demo mode

If Lakebase is not configured, the Streamlit frontend starts in **DEMO FALLBACK** mode with a small synthetic showcase dataset. The UI visibly labels this state. Demo records exist only to allow reviewers to inspect UX before infrastructure setup and must not be submitted as live biodiversity findings.

---

## Responsible AI / scientific integrity

BiotaFlux explicitly separates:

- **Observed:** API records, locations, dates, source metadata.
- **Derived:** centroids, grid novelty, evidence quality, Surprise Score.
- **Hypothesis:** possible ecological interpretations that require review.
- **Reviewed conclusion:** a human-recorded investigation outcome.

See [`docs/RESPONSIBLE_AI.md`](docs/RESPONSIBLE_AI.md).

---

## Author

**Gonçalo Pedro** — Databricks AI Bootcamp capstone project.
