# ADR-0003: Proveedor central de IA

## Estado: Aceptado

## Contexto

El servicio necesita modelos de lenguaje para generar respuestas y embeddings para indexación. Se evaluó quién provee y administra las credenciales.

## Decisión

La **plataforma** paga y administra centralmente las credenciales de IA. Los clientes no traen sus propias claves (sin BYOK). Los modelos son configurables por el superadministrador desde la administración, no fijos en el código.

## Consecuencias

- Positivas: experiencia simple para el cliente, control central de costes y calidad, cambio de modelo sin tocar código.
- Negativas: la plataforma asume el coste de IA; un uso abusivo puede encarecer la operación (mitigado por cuotas de consultas).

## Alternativas consideradas

- BYOK del cliente (descartado: el propietario eligió central).
- Central + BYOK en planes superiores (descartado en la entrevista).
- Modelos locales en el VPS (descartado: coste de hardware y calidad).
