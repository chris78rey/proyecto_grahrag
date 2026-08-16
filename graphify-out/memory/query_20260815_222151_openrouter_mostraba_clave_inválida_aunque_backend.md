---
type: "query"
date: "2026-08-15T22:21:51.853368+00:00"
question: "OpenRouter mostraba clave inválida aunque backend/.env tenía una clave válida"
contributor: "graphify"
outcome: "corrected"
correction: "Comparar la variable de entorno con backend/.env; Pydantic prioriza variables del entorno sobre env_file."
source_nodes: ["OPENROUTER_API_KEY", "Settings", "langgraph_flow"]
---

# Q: OpenRouter mostraba clave inválida aunque backend/.env tenía una clave válida

## Answer

La variable OPENROUTER_API_KEY del entorno de Windows sobrescribía la de backend/.env. Se verificó OpenRouter HTTP 200 y se reinició Uvicorn heredando explícitamente la clave del archivo.

## Outcome

- Signal: corrected
- Correction: Comparar la variable de entorno con backend/.env; Pydantic prioriza variables del entorno sobre env_file.

## Source Nodes

- OPENROUTER_API_KEY
- Settings
- langgraph_flow