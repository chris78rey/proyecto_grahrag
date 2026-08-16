---
type: "query"
date: "2026-08-15T22:13:52.314012+00:00"
question: "Quitar la cuota de 20 consultas del plan básico durante pruebas"
contributor: "graphify"
outcome: "useful"
correction: "Usar 0 como sentinel explícito de cuota ilimitada y mantener límites positivos para planes pagados."
source_nodes: ["plan_quota", "check_query_quota", "Settings"]
---

# Q: Quitar la cuota de 20 consultas del plan básico durante pruebas

## Answer

Se configuró PLAN_FREE_QUERIES=0 y check_query_quota interpreta 0 como ilimitado; los planes intermedio y plus conservan 500 y 1000.

## Outcome

- Signal: useful
- Correction: Usar 0 como sentinel explícito de cuota ilimitada y mantener límites positivos para planes pagados.

## Source Nodes

- plan_quota
- check_query_quota
- Settings