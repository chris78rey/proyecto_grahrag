---
type: "query"
date: "2026-08-15T21:08:53.691010+00:00"
question: "Por qué el botón de eliminar no quitaba el documento"
contributor: "graphify"
outcome: "corrected"
correction: "Confirmar primero la eliminación de chunks y documento en PostgreSQL; ejecutar Neo4j y S3 después como limpiezas best-effort con logging."
source_nodes: ["backend/app/api/routes/documents.py", "backend/app/storage/neo4j_graph.py", "backend/app/storage/s3_store.py"]
---

# Q: Por qué el botón de eliminar no quitaba el documento

## Answer

El endpoint intentaba limpiar Neo4j y S3 antes de confirmar el borrado en PostgreSQL; cualquier error externo hacía rollback y el documento permanecía.

## Outcome

- Signal: corrected
- Correction: Confirmar primero la eliminación de chunks y documento en PostgreSQL; ejecutar Neo4j y S3 después como limpiezas best-effort con logging.

## Source Nodes

- backend/app/api/routes/documents.py
- backend/app/storage/neo4j_graph.py
- backend/app/storage/s3_store.py