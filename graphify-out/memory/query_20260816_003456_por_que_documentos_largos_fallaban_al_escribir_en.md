---
type: "query"
date: "2026-08-16T00:34:56.823238+00:00"
question: "Por que documentos largos fallaban al escribir en Neo4j"
contributor: "graphify"
outcome: "corrected"
correction: "No usar la duracion medida como timeout; configurar el timeout en la operacion Neo4j y escribir en lote."
source_nodes: ["Neo4jStore index_document"]
---

# Q: Por que documentos largos fallaban al escribir en Neo4j

## Answer

El timeout se verificaba al finalizar la etapa y no interrumpia una consulta. Se corrigio con UNWIND por lotes de 250 y timeout real de 60 s por consulta; los fallos JSON del extractor activan fallback heuristico y no son la causa del estado failed.

## Outcome

- Signal: corrected
- Correction: No usar la duracion medida como timeout; configurar el timeout en la operacion Neo4j y escribir en lote.

## Source Nodes

- Neo4jStore index_document