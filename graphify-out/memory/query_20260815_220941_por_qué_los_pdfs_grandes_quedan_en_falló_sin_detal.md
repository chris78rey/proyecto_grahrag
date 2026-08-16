---
type: "query"
date: "2026-08-15T22:09:41.249377+00:00"
question: "Por qué los PDFs grandes quedan en Falló sin detalle"
contributor: "graphify"
outcome: "useful"
correction: "Persistir error_detail y etapa en Document/API/frontend; luego optimizar o medir embeddings y extraccion_grafo para documentos grandes."
source_nodes: ["Document", "index_document", "Embedder", "extract_semantic_graph"]
---

# Q: Por qué los PDFs grandes quedan en Falló sin detalle

## Answer

El modelo Document solo persiste status y el frontend muestra Falló para cualquier excepción. El worker registra la excepción únicamente con logger.exception. Los archivos grandes tienen mayor riesgo de superar el límite de 30 segundos por etapa, enviar un lote grande de embeddings y ejecutar extracción semántica secuencial por fragmento. Los logs disponibles muestran documentos pequeños exitosos entre 4.44 y 14.65 segundos, pero no contienen el intento fallido actual.

## Outcome

- Signal: useful
- Correction: Persistir error_detail y etapa en Document/API/frontend; luego optimizar o medir embeddings y extraccion_grafo para documentos grandes.

## Source Nodes

- Document
- index_document
- Embedder
- extract_semantic_graph