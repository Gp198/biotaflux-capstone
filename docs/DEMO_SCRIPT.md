# Five-minute Capstone Demo Script

## 0:00-0:40 — Problem
“Biodiversity data is growing, but a raw map does not tell us which new observations deserve investigation. BiotaFlux ranks unusual distribution signals while explicitly separating evidence from ecological causality.”

## 0:40-1:30 — Spark pipeline
Show the Databricks job DAG and successful tasks:
GBIF → Wikimedia → Silver → Gold → Lakebase → embeddings.
Point out that GBIF is the structured occurrence source and Wikimedia is the unstructured RAG corpus.

## 1:30-2:20 — Databricks App
Open Observatory. Show LIVE LAKEBASE status, the arc map and Priority Signals. Open Species Intelligence and show evidence rows and transparent score features.

## 2:20-3:10 — Semantic retrieval
In Supervisor Agent ask:

> Search the evidence for species signals that may be consistent with northward distribution change. Clearly separate observed evidence from hypotheses.

Show the `search_species_knowledge` tool call and grounded response.

## 3:10-4:10 — Real agent write
Ask:

> List unresolved signals above 70 with evidence quality above 0.8. Create an investigation for the highest-priority one with a rationale that mentions sampling-bias review.

Show `list_surprise_signals` followed by `create_investigation`.
Then refresh Investigation Lab and show the new row.

## 4:10-4:40 — Second write
Ask:

> Add that species to the watchlist and add an investigation note saying that independent ecological evidence is required before confirming a range shift.

Show both write tool calls.

## 4:40-5:00 — Responsible AI close
Open Pipeline & Trust.
“BiotaFlux does not claim to predict biodiversity. It detects observational surprise, retrieves evidence and creates an auditable path to human review.”
