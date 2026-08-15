# ADR-0008: Modelos OpenRouter + OpenAI Embeddings

## Estado: Aceptado

## Contexto

La generación de respuestas y la vectorización requieren modelos concretos. La decisión afecta coste, calidad y flexibilidad.

## Decisión

- **Generación**: OpenRouter, con un **modelo principal configurable** por el superadministrador y un **fallback secundario**.
- **Embeddings**: OpenAI Embeddings (administrados centralmente).
- El proveedor es una abstracción en el código; cambiar de modelo no exige cambios estructurales.

## Consecuencias

- Positivas: flexibilidad para cambiar de modelo sin reimplementar; un solo proveedor de embeddings estable; fallback ante caídas del modelo principal.
- Negativas: dependencia de OpenRouter y OpenAI; coste variable por consumo.

## Alternativas consideradas

- OpenAI completo para generación y embeddings (descartado: menos flexibilidad de modelos).
- Gemini completo (descartado en la entrevista).
- Modelo único sin fallback (descartado: sin resiliencia).
