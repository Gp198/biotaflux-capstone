# Data Model

## Delta tables

### `main.biotaflux_bronze.gbif_occurrences_raw`
Raw API payload with BiotaFlux window/taxon metadata and ingestion timestamp.

### `main.biotaflux_bronze.species_context`
Unstructured Wikimedia context used for semantic retrieval.

### `main.biotaflux_silver.occurrences`
Normalized occurrence records with geospatial grid cells and quality fields.

### `main.biotaflux_gold.surprise_signals`
One ranked signal per configured taxon, with transparent feature values.

### `main.biotaflux_gold.climate_context`
Optional Open-Meteo context for high-priority signals. `context_only=true` by construction.

## Lakebase tables

### `species`
Taxonomic identity and unstructured context metadata.

### `surprise_signals`
Current operational copy of Gold signals plus review state.

### `signal_evidence`
Recent occurrence records that let reviewers inspect provenance without querying the full lakehouse history.

### `investigations`
Human/agent-created review cases.

### `investigation_notes`
Auditable evidence/hypothesis/review notes.

### `watchlist`
Species selected for continued monitoring.

### `knowledge_documents`
Unstructured evidence text plus `VECTOR(384)` embeddings.

### `agent_actions`
Best-effort audit log of MCP calls and outputs.

### `sync_runs`
Optional operational pipeline audit metadata.
