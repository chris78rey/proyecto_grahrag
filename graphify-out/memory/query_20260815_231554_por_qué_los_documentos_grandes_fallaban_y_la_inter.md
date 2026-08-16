---
type: "query"
date: "2026-08-15T23:15:54.159778+00:00"
question: "Por qué los documentos grandes fallaban y la interfaz mostraba etapa desconocida"
contributor: "graphify"
outcome: "corrected"
correction: "Detener los procesos duplicados, arrancar exactamente un API y un worker desde backend/.venv, y normalizar name/text y entity_type/type antes de validar el JSON."
source_nodes: ["backend/app/workers/tasks.py", "backend/app/ingestion/entity_extractor.py", "frontend/app/organizations/[orgId]/documents/panel.tsx"]
---

# Q: Por qué los documentos grandes fallaban y la interfaz mostraba etapa desconocida

## Answer

Había dos causas: Uvicorn y Celery estaban duplicados, y el navegador estaba atendido por procesos antiguos que no escribían observabilidad; además OpenRouter devolvía entidades con id/type/text mientras el extractor esperaba name/entity_type. Se agregó normalización de alias y prueba.

## Outcome

- Signal: corrected
- Correction: Detener los procesos duplicados, arrancar exactamente un API y un worker desde backend/.venv, y normalizar name/text y entity_type/type antes de validar el JSON.

## Source Nodes

- backend/app/workers/tasks.py
- backend/app/ingestion/entity_extractor.py
- frontend/app/organizations/[orgId]/documents/panel.tsx