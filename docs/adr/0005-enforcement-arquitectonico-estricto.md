# ADR-0005: Enforcement arquitectónico estricto

## Estado: Aceptado

## Contexto

En proyectos anteriores, la arquitectura se definió por escrito pero en producción se descubrió que algunos componentes obligatorios **no se usaban** porque el LLM o el desarrollador no los tomaba en cuenta. Un documento descriptivo no garantiza cumplimiento.

## Decisión

La arquitectura se convierte en un **contrato máquina-legible** (`architecture/contract.yaml`) con enforcement estricto:

1. **Cadena de trazabilidad**: cada requisito → componente → módulo de código esperado → prueba obligatoria → métrica de producción.
2. **Gate de CI**: si un componente con `obligatorio: true` carece de código, de su prueba obligatoria o de telemetría, el merge se **bloquea**.
3. **Gate de despliegue**: en el smoke test post-deploy, cada `metrica_produccion` debe emitir al menos un evento real.
4. **Excepciones**: solo mediante un **ADR nuevo** que actualice primero el contrato y Graphify, y después el código. Nunca al revés.

El contrato define 10 componentes obligatorios (web, bot Telegram, API, LangGraph, LangChain, Celery/Redis, PostgreSQL+pgvector, Neo4j, LangSmith, S3).

## Consecuencias

- Positivas: un componente declarado pero no implementado **falla el CI**; la arquitectura y el código no pueden divergir silenciosamente.
- Negativas: coste inicial de mantener el contrato; un ADR de excepción requiere actualizar contrato + grafo antes del cambio (proceso más lento pero deliberado).

## Alternativas consideradas

- Solo advertencias en CI (descartado: no evita la divergencia silenciosa).
- Revisión manual de arquitectura al final (descartado: es el modelo que falló en proyectos anteriores).
- Sin verificación (descartado: el problema original).
