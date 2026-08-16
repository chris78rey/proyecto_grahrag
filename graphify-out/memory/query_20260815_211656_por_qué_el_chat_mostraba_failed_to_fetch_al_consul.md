---
type: "query"
date: "2026-08-15T21:16:56.074322+00:00"
question: "Por qué el chat mostraba Failed to fetch al consultar una fuente lista"
contributor: "graphify"
outcome: "corrected"
correction: "Actualizar OPENROUTER_API_KEY en backend/.env y reiniciar Uvicorn; mantener el manejo de errores para evitar un 500 genérico."
source_nodes: ["frontend/app/organizations/[orgId]/chat/panel.tsx", "backend/app/api/routes/queries.py", "backend/app/orchestration/langgraph_flow.py"]
---

# Q: Por qué el chat mostraba Failed to fetch al consultar una fuente lista

## Answer

La red, CORS y frontend estaban funcionando. El endpoint devolvía 500 porque OpenRouter respondía 401 User not found con la clave configurada. Se añadió manejo de AuthenticationError para devolver una advertencia clara.

## Outcome

- Signal: corrected
- Correction: Actualizar OPENROUTER_API_KEY en backend/.env y reiniciar Uvicorn; mantener el manejo de errores para evitar un 500 genérico.

## Source Nodes

- frontend/app/organizations/[orgId]/chat/panel.tsx
- backend/app/api/routes/queries.py
- backend/app/orchestration/langgraph_flow.py