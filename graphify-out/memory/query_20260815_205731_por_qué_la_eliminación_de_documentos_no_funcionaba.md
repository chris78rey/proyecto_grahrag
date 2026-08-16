---
type: "corrected"
date: "2026-08-15T20:57:31.824762+00:00"
question: "Por qué la eliminación de documentos no funcionaba después de implementar DELETE"
contributor: "graphify"
outcome: "corrected"
correction: "Reiniciar el proceso Uvicorn después de cambios backend y verificar OpenAPI antes de probar desde el navegador."
source_nodes: ["delete_document", "documents.py", "Neo4jStore", "S3Store"]
---

# Q: Por qué la eliminación de documentos no funcionaba después de implementar DELETE

## Answer

El código y el frontend estaban actualizados, pero el proceso Uvicorn activo seguía exponiendo solo GET y POST porque no se recargó.

## Outcome

- Signal: corrected
- Correction: Reiniciar el proceso Uvicorn después de cambios backend y verificar OpenAPI antes de probar desde el navegador.

## Source Nodes

- delete_document
- documents.py
- Neo4jStore
- S3Store