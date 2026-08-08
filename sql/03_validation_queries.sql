-- Core validation queries for screenshots/submission evidence.

SELECT severity, COUNT(*) AS signals, ROUND(AVG(surprise_score)::numeric, 1) AS avg_score
FROM biotaflux.surprise_signals
GROUP BY severity
ORDER BY avg_score DESC;

SELECT COUNT(*) AS docs,
       COUNT(embedding) AS embedded_docs,
       MIN(vector_dims(embedding)) AS min_dims,
       MAX(vector_dims(embedding)) AS max_dims
FROM biotaflux.knowledge_documents;

SELECT indexname, indexdef
FROM pg_indexes
WHERE schemaname = 'biotaflux'
  AND tablename = 'knowledge_documents';

SELECT COUNT(*) AS investigations FROM biotaflux.investigations;
SELECT COUNT(*) AS agent_actions FROM biotaflux.agent_actions;

SELECT tool_name, success, created_at
FROM biotaflux.agent_actions
ORDER BY created_at DESC
LIMIT 20;
