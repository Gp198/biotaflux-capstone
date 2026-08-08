-- OPTIONAL: only run this if Lakebase Search has been enabled for the project.
-- It adds the storage-backed lakebase_ann index while keeping the same VECTOR(384) data.

CREATE EXTENSION IF NOT EXISTS lakebase_vector CASCADE;

DROP INDEX IF EXISTS biotaflux.knowledge_embedding_lakebase_ann;
CREATE INDEX knowledge_embedding_lakebase_ann
ON biotaflux.knowledge_documents
USING lakebase_ann (embedding vector_cosine_ops);
