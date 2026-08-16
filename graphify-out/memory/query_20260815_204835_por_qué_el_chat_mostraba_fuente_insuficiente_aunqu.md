---
type: "query"
date: "2026-08-15T20:48:35.627450+00:00"
question: "Por qué el chat mostraba fuente insuficiente aunque el proyecto estaba corriendo"
contributor: "graphify"
outcome: "corrected"
correction: "Verificar primero el estado del documento y la cantidad de embeddings por organización; esperar a que el documento pase a ready antes de probar el chat."
source_nodes: ["_retrieve semantic_search index_document Embedder"]
---

# Q: Por qué el chat mostraba fuente insuficiente aunque el proyecto estaba corriendo

## Answer

La organización consultada tenía documentos en estado pending y no tenía embeddings disponibles. La tarea Celery index_document terminó la extracción, generó embeddings con OpenAI y guardó los fragmentos en PostgreSQL/pgvector; después semantic_search encontró resultados y el chat respondió rápidamente.

## Outcome

- Signal: corrected
- Correction: Verificar primero el estado del documento y la cantidad de embeddings por organización; esperar a que el documento pase a ready antes de probar el chat.

## Source Nodes

- _retrieve semantic_search index_document Embedder