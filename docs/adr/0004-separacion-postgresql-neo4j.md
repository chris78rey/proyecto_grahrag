# ADR-0004: Separación PostgreSQL/pgvector y Neo4j

## Estado: Aceptado

## Contexto

El conocimiento GraphRAG necesita dos tipos de datos: datos comerciales relacionales (usuarios, planes, pagos, conversaciones) y conocimiento semántico (entidades, conceptos, relaciones). Se decidió la arquitectura de almacenamiento.

## Decisión

- **PostgreSQL + pgvector**: datos comerciales del SaaS, embeddings de fragmentos y búsqueda semántica.
- **Neo4j**: entidades, conceptos y relaciones del GraphRAG, con recorrido de grafo para ampliar contexto.
- Los sistemas se comunican solo a través de la capa de orquestación (LangGraph); no hay acceso directo cruzado entre sí desde los clientes.

## Consecuencias

- Positivas: cada motor optimiza su dominio (relacional/vectorial vs. grafo); separación de responsabilidades; escala independiente.
- Negativas: dos bases que sincronizar; coste operativo; riesgo de consistencia eventual entre indexación y grafo.

## Alternativas consideradas

- Solo PostgreSQL+pgvector para todo (descartado: perdería recorrido de grafo nativo).
- Solo Neo4j (descartado: no adecuado para datos transaccionales/comerciales).
- Unificar en un único motor documental (no considerado: contradice el stack aprobado).
