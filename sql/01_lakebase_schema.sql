-- BiotaFlux Lakebase operational schema
-- Core schema uses standard pgvector so it works without the Lakebase Search beta.
-- See 01b_optional_lakebase_search.sql if Lakebase Search is enabled.

CREATE EXTENSION IF NOT EXISTS databricks_auth;
CREATE EXTENSION IF NOT EXISTS vector;

CREATE SCHEMA IF NOT EXISTS biotaflux;

CREATE TABLE IF NOT EXISTS biotaflux.species (
    taxon_key BIGINT PRIMARY KEY,
    scientific_name TEXT NOT NULL,
    common_name TEXT,
    kingdom TEXT,
    phylum TEXT,
    class_name TEXT,
    family TEXT,
    description TEXT,
    wikipedia_extract TEXT,
    page_url TEXT,
    thumbnail_url TEXT,
    updated_at TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE TABLE IF NOT EXISTS biotaflux.surprise_signals (
    signal_id TEXT PRIMARY KEY,
    taxon_key BIGINT NOT NULL REFERENCES biotaflux.species(taxon_key),
    scientific_name TEXT NOT NULL,
    common_name TEXT,
    surprise_score DOUBLE PRECISION NOT NULL CHECK (surprise_score BETWEEN 0 AND 100),
    severity TEXT NOT NULL CHECK (severity IN ('stable','watch','emerging','high','exceptional')),
    baseline_latitude DOUBLE PRECISION,
    baseline_longitude DOUBLE PRECISION,
    recent_latitude DOUBLE PRECISION,
    recent_longitude DOUBLE PRECISION,
    distance_km DOUBLE PRECISION,
    baseline_count INTEGER,
    recent_count INTEGER,
    novel_cell_ratio DOUBLE PRECISION,
    evidence_quality DOUBLE PRECISION CHECK (evidence_quality BETWEEN 0 AND 1),
    latest_event_date DATE,
    country_code TEXT,
    status TEXT NOT NULL DEFAULT 'new' CHECK (status IN ('new','monitor','investigating','review','confirmed_shift','sampling_artifact','insufficient_evidence','closed')),
    reviewer_note TEXT,
    reviewed_by TEXT,
    reviewed_at TIMESTAMPTZ,
    updated_at TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE INDEX IF NOT EXISTS idx_signals_score ON biotaflux.surprise_signals (surprise_score DESC);
CREATE INDEX IF NOT EXISTS idx_signals_status ON biotaflux.surprise_signals (status);
CREATE INDEX IF NOT EXISTS idx_signals_taxon ON biotaflux.surprise_signals (taxon_key);

CREATE TABLE IF NOT EXISTS biotaflux.signal_evidence (
    evidence_id BIGSERIAL PRIMARY KEY,
    signal_id TEXT NOT NULL REFERENCES biotaflux.surprise_signals(signal_id) ON DELETE CASCADE,
    occurrence_key BIGINT NOT NULL,
    event_date DATE,
    latitude DOUBLE PRECISION,
    longitude DOUBLE PRECISION,
    locality TEXT,
    basis_of_record TEXT,
    occurrence_url TEXT,
    source TEXT NOT NULL DEFAULT 'GBIF',
    coordinate_uncertainty_m DOUBLE PRECISION,
    created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    UNIQUE(signal_id, occurrence_key)
);

CREATE TABLE IF NOT EXISTS biotaflux.investigations (
    investigation_id BIGSERIAL PRIMARY KEY,
    signal_id TEXT NOT NULL REFERENCES biotaflux.surprise_signals(signal_id),
    title TEXT NOT NULL,
    rationale TEXT NOT NULL,
    status TEXT NOT NULL DEFAULT 'open' CHECK (status IN ('open','review','confirmed_shift','sampling_artifact','insufficient_evidence','closed')),
    created_by TEXT NOT NULL,
    created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE TABLE IF NOT EXISTS biotaflux.investigation_notes (
    note_id BIGSERIAL PRIMARY KEY,
    investigation_id BIGINT NOT NULL REFERENCES biotaflux.investigations(investigation_id) ON DELETE CASCADE,
    note TEXT NOT NULL,
    evidence_type TEXT NOT NULL DEFAULT 'analysis',
    author TEXT NOT NULL,
    created_at TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE TABLE IF NOT EXISTS biotaflux.watchlist (
    watchlist_id BIGSERIAL PRIMARY KEY,
    taxon_key BIGINT NOT NULL REFERENCES biotaflux.species(taxon_key),
    scientific_name TEXT NOT NULL,
    note TEXT,
    created_by TEXT NOT NULL,
    created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    UNIQUE(taxon_key)
);

CREATE TABLE IF NOT EXISTS biotaflux.knowledge_documents (
    document_id BIGSERIAL PRIMARY KEY,
    taxon_key BIGINT NOT NULL REFERENCES biotaflux.species(taxon_key),
    scientific_name TEXT NOT NULL,
    title TEXT NOT NULL,
    body TEXT NOT NULL,
    source TEXT NOT NULL,
    source_url TEXT,
    embedding VECTOR(384),
    model_name TEXT,
    updated_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    UNIQUE(taxon_key, source)
);

CREATE INDEX IF NOT EXISTS knowledge_embedding_hnsw
ON biotaflux.knowledge_documents
USING hnsw (embedding vector_cosine_ops)
WITH (m = 16, ef_construction = 64);

CREATE TABLE IF NOT EXISTS biotaflux.agent_actions (
    action_id BIGSERIAL PRIMARY KEY,
    tool_name TEXT NOT NULL,
    input_payload JSONB NOT NULL DEFAULT '{}'::jsonb,
    output_payload JSONB NOT NULL DEFAULT '{}'::jsonb,
    success BOOLEAN NOT NULL DEFAULT TRUE,
    created_at TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE TABLE IF NOT EXISTS biotaflux.sync_runs (
    sync_run_id BIGSERIAL PRIMARY KEY,
    pipeline_name TEXT NOT NULL,
    status TEXT NOT NULL,
    records_read BIGINT DEFAULT 0,
    records_written BIGINT DEFAULT 0,
    started_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    finished_at TIMESTAMPTZ,
    details JSONB NOT NULL DEFAULT '{}'::jsonb
);
