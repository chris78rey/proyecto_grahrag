---
type: "query"
date: "2026-08-15T23:53:46.790929+00:00"
question: "Optimizar extracción semántica de la ingesta"
contributor: "graphify"
outcome: "corrected"
correction: "Validar las pruebas nuevas inmediatamente; ante 401 validar el primer lote de forma secuencial y usar fallback heurístico para el documento."
---

# Q: Optimizar extracción semántica de la ingesta

## Answer

Se implementaron lotes de 8, máximo 3 solicitudes concurrentes, cliente OpenRouter reutilizado y fallback único ante 401. La primera ejecución de pruebas tuvo un error de paréntesis en una prueba nueva y se corrigió antes de validar 14 pruebas.

## Outcome

- Signal: corrected
- Correction: Validar las pruebas nuevas inmediatamente; ante 401 validar el primer lote de forma secuencial y usar fallback heurístico para el documento.