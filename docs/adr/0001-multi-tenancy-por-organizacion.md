# ADR-0001: Multi-tenancy por organización

## Estado: Aceptado

## Contexto

El servicio se vende a empresas que cargan documentación privada. Cada cliente debe ver únicamente sus propias fuentes, conversaciones y datos comerciales. Sin un modelo de aislamiento explícito, los errores de implementación pueden filtrar datos entre clientes.

## Decisión

Cada empresa es un **tenant** (organización) con roles internos: Propietario, Administrador y Miembro. Toda tabla de negocio incluye `organization_id` y toda consulta de datos se filtra por él. Los documentos, conversaciones, cuotas y suscripciones pertenecen a una única organización.

## Consecuencias

- Positivas: aislamiento claro, permisos por rol, base para cuotas y facturación por tenant.
- Negativas: complejidad en consultas (siempre filtrar por tenant), riesgo de olvidar el filtro en algún endpoint (mitigado por TDD y revisión de seguridad).

## Alternativas consideradas

- Cuenta individual sin organizaciones (descartado: el mercado objetivo es B2B).
- Ambos modelos coexistiendo desde el inicio (descartado: añade complejidad sin beneficio inicial).
