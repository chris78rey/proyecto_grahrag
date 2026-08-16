---
type: "query"
date: "2026-08-15T21:36:40.689428+00:00"
question: "¿Cómo convertir el RAG vectorial con Neo4j en un GraphRAG fuerte?"
contributor: "graphify"
outcome: "useful"
correction: "Procesar el texto por chunk y página permite conservar procedencia exacta; las relaciones deben tener una identidad de evidencia por documento y chunk."
source_nodes: ["backend/app/ingestion/entity_extractor.py", "backend/app/workers/tasks.py", "backend/app/storage/neo4j_graph.py"]
---

# Q: ¿Cómo convertir el RAG vectorial con Neo4j en un GraphRAG fuerte?

## Answer

La ingesta ahora extrae entidades y relaciones semánticas por chunk con un LLM vía OpenRouter, usa fallback heurístico y persiste cada relación con document_id, chunk_index, page_number, evidencia textual y confianza; también conserva nodos Chunk.

## Outcome

- Signal: useful
- Correction: Procesar el texto por chunk y página permite conservar procedencia exacta; las relaciones deben tener una identidad de evidencia por documento y chunk.

## Source Nodes

- backend/app/ingestion/entity_extractor.py
- backend/app/workers/tasks.py
- backend/app/storage/neo4j_graph.py