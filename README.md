# BiotaFlux
## AI Observatory for Emerging Biodiversity Shifts

**Detect when life begins to move beyond where history says it should be.**

BiotaFlux is an evidence-aware biodiversity intelligence platform built as a Databricks AI Bootcamp capstone. It combines large-scale biodiversity occurrence data, unstructured ecological context, semantic retrieval, operational Lakebase workflows, a custom MCP server, and a governed AI agent that can both retrieve evidence and perform auditable write actions.

> **Scientific boundary:** the BiotaFlux Surprise Score is a deterministic observation-anomaly ranking heuristic. It is **not** a probability of a true ecological range shift and must not be presented as proof of migration, invasion, abundance change, or climate causation.

---

## Final project status

- Databricks App: **LIVE LAKEBASE**
- Spark pipeline: **Stages 01-07 validated**
- Lakebase operational database: **connected and live**
- Semantic evidence: **VECTOR(384)** with `sentence-transformers/all-MiniLM-L6-v2`
- Custom MCP: **Streamable HTTP**, `/mcp`
- MCP readiness: **database + embeddings validated**
- Supervisor Agent: **connected to `mcp-biotaflux`**
- Agent reads: **validated**
- Agent semantic retrieval: **validated**
- Agent writes: **validated and persisted to Lakebase**
- Human-in-the-loop scientific review: **enforced by design**

---

## Official capstone requirement coverage

The official capstone requires a Spark pipeline, at least one third-party API, processing of unstructured data, a Databricks App frontend, and an AI agent that can search/retrieve and also take real write actions against the project's data.

| Official requirement | BiotaFlux implementation | Evidence |
|---|---|---|
| Spark data pipeline | Seven Databricks/Spark stages from raw GBIF ingestion to Gold signals, Lakebase publish, semantic evidence and optional climate context | `evidence/06_pipeline_and_trust.png` |
| Third-party API | GBIF, Wikimedia and optional Open-Meteo historical climate context | Pipeline + source modules |
| Unstructured data | Wikimedia species extracts and evidence narratives embedded with MiniLM | `evidence/11_test2_results_part1.png` |
| Databricks App frontend | Observatory, Range Shift Explorer, Species Intelligence, Investigation Lab, Agent Console, Pipeline & Trust | `evidence/01_...` through `06_...` |
| AI agent that does stuff | Supervisor Agent + custom MCP with retrieval and real Lakebase writes | `evidence/07_...` through `17_...` |

Official brief: https://github.com/EcZachly/databricks-ai-bootcamp-capstone

---

## What BiotaFlux does

BiotaFlux compares an observed historical baseline with recent species occurrence records and surfaces geographically unusual observation patterns for review. It does not automatically declare a biological range shift. Instead, it creates a transparent investigation workflow in which evidence, derived metrics, semantic context, and human review remain explicitly separated.

The final live application currently exposes 29,850 evidence records and a ranked set of emerging biodiversity signals. Reviewers can inspect the signal ledger, occurrence evidence, Wikimedia ecological context, investigation state, and the methodology behind the Surprise Score.

---

## Architecture

```text
GBIF Species + Occurrence API       Wikimedia API       Open-Meteo (context only)
              |                         |                         |
              +------------+------------+-------------------------+
                           |
                           v
                    Databricks / Spark
                           |
             +-------------+-------------+
             |                           |
             v                           v
        Bronze Delta                Silver Delta
      raw occurrences           quality + geospatial
             |                           |
             +-------------+-------------+
                           |
                           v
                       Gold Delta
               Surprise Signals + aggregates
                           |
                           v
                        Lakebase
       species | surprise_signals | signal_evidence
 investigations | notes | watchlist | agent_actions
                 knowledge_documents VECTOR(384)
                      /          \
                     /            \
                    v              v
         Databricks App       mcp-biotaflux
            Streamlit         Streamable HTTP
                    \              /
                     \            /
                      v          v
                    Supervisor Agent
                         |
                         v
                Human ecological review
```

Lakebase is used for operational state and agent writes. High-volume analytical processing remains in Delta/Spark. This separates lakehouse analytics from low-latency operational workflows.

---

## Spark pipeline

| Stage | Purpose |
|---|---|
| 01 - GBIF ingestion | Resolve taxa and ingest occurrence records into Bronze |
| 02 - Species context | Retrieve Wikimedia unstructured species context |
| 03 - Silver quality | Normalize, validate coordinates, deduplicate and derive grid features |
| 04 - Gold signals | Build historical/recent aggregates and deterministic Surprise Signals |
| 05 - Publish to Lakebase | Persist operational signals, evidence, species and audit state |
| 06 - Semantic evidence | Chunk text, create 384-D embeddings, persist vectors and ANN index |
| 07 - Climate context | Optional Open-Meteo contextual enrichment with causal inference disabled |

---

## Surprise Score

The score is transparent and bounded:

```text
45% geographic displacement
25% novel grid-cell evidence
20% recent evidence volume
10% evidence quality
+ optional small climate-context modifier
```

Current severity bands:

- 80-100: exceptional
- 65-79.9: high
- 45-64.9: emerging
- 25-44.9: watch
- below 25: stable

The score is an investigation-ranking heuristic, not a biological probability.

---

## Semantic retrieval / RAG-ready evidence layer

Stage 06 creates a semantic evidence corpus from unstructured Wikimedia species text and BiotaFlux signal narratives.

- Model: `sentence-transformers/all-MiniLM-L6-v2`
- Dimensions: `384`
- Storage: Lakebase `VECTOR(384)`
- ANN index: validated
- Retrieval tool: `search_species_knowledge`

The live agent test successfully searched the knowledge base for **"unusual geographic distribution or northward range expansion"**, returned ranked passages by similarity, identified source URLs and model metadata, and clearly separated retrieved ecological context from current BiotaFlux observations and causal conclusions.

See `evidence/10_test2_tool_call.png` through `evidence/13_test2_summary.png`.

---

## MCP + Agent capabilities

### Read / retrieval tools

- `list_surprise_signals`
- `get_signal_evidence`
- `search_species_knowledge`

### Governed write tools

- `create_investigation`
- `add_investigation_note`
- `update_investigation_status`
- `add_species_to_watchlist`
- `resolve_signal`

The Agent Console exposes this tool surface directly to reviewers.

---

## Final live agent validation

Four end-to-end tests were executed successfully.

### Test 1 - Structured ranking

Prompt:

> Which biodiversity signals have the highest Surprise Scores? Rank them and clearly distinguish observed evidence from derived metrics.

Result: the agent called `list_surprise_signals`, returned real signal IDs and ranked signals, then separated raw observed evidence from deterministic derived metrics. It also repeated the scientific boundary that the Surprise Score is not a probability.

Evidence: `07_test1_tool_output.png`, `08_test1_ranked_answer.png`, `09_test1_interpretation.png`.

### Test 2 - Semantic retrieval

Prompt:

> Search the BiotaFlux knowledge base for ecological context related to unusual geographic distribution or northward range expansion.

Result: the agent called `search_species_knowledge`, retrieved 10 vector-ranked passages, surfaced Wikimedia source URLs, similarities and MiniLM model metadata, and explicitly stated that retrieved ecological context does not prove the current signals represent true range shifts.

Evidence: `10_test2_tool_call.png` through `13_test2_summary.png`.

### Test 3 - Real agent write

Prompt:

> Create an investigation for the highest-ranked unresolved signal. Use only a real signal_id returned by BiotaFlux and explain why investigation is justified without claiming ecological causation.

Result: the agent first retrieved the ranked unresolved signals, selected the real signal for **Abubilla / Upupa epops**, then persisted a new investigation to Lakebase. The response returned `persisted: true`, `status: open`, and `human_review_required: true`.

Evidence: `14_test3_signal_selection.png`, `15_test3_investigation_created.png`.

### Test 4 - Auditable human-review note

Prompt:

> Add a note to that investigation stating that independent human ecological review is required before any biological interpretation.

Result: the agent called `add_investigation_note`, persisted the note, labelled it `human_review_requirement`, and attached it to the exact investigation created in Test 3.

Evidence: `16_test4_note_added.png`.

Finally, the live Investigation Lab refreshed from Lakebase and displayed **2 open investigations**, proving that the agent write was reflected in the operational application state.

Evidence: `17_investigation_lab_after_agent_write.png`.

---

## Scientific and Responsible AI safeguards

BiotaFlux explicitly distinguishes:

- **Observed evidence:** occurrence records, coordinates, dates, counts and source metadata.
- **Derived metrics:** centroids, displacement, grid novelty, evidence quality and Surprise Score.
- **Contextual information:** Wikimedia and optional weather/climate context.
- **Agent recommendation:** investigation prioritization or workflow action.
- **Human-confirmed conclusion:** reviewer-controlled biological interpretation.

The system never treats absence of GBIF records as species absence and never automatically confirms migration, invasion, population growth or climate causation.

---

## Security and operational integrity

- Databricks App service identities are used for Lakebase access.
- Database access uses temporary Databricks OAuth credentials.
- SSL/TLS is required.
- No database password is stored in application code.
- Agent writes are designed to preserve rationale and auditability.
- MCP health/readiness endpoints validate service and database readiness before use.

---

## Evidence gallery

The `evidence/` folder contains 17 final screenshots covering:

1. Live Observatory
2. Live Range Shift Explorer
3. Live Species Intelligence
4. Live Investigation Lab
5. Agent Console
6. Pipeline & Trust
7-9. Structured ranking test
10-13. Semantic retrieval test
14-15. Investigation creation
16. Investigation note write
17. Lakebase persistence visible in the UI

---

## Submission links

Fill these three values before submitting:

- **GitHub repository:** `https://github.com/Gp198/biotaflux-capstone`
- **BiotaFlux Databricks App:** `https://biotaflux-7474647145486350.aws.databricksapps.com/`
- **BiotaFlux MCP App:** `https://mcp-biotaflux-7474647145486350.aws.databricksapps.com`

Agent name used in evidence: `biotaflux-ai-agent`.

---

## Author

**Gonçalo Pedro**  
Databricks AI Bootcamp Capstone - BiotaFlux
