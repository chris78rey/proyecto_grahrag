---
slug: arquitectura-graphrag-saas
status: approved
intent: clear
review_required: false
pending-action: write .omo/plans/arquitectura-graphrag-saas.md
approach: Documentar una arquitectura C4 y decisiones operativas completas, incorporarlas al corpus y reconstruir Graphify antes de implementar el producto.
---

# Draft: arquitectura-graphrag-saas

## Components (topology ledger)
<!-- Lock the SHAPE before depth. One row per top-level component that can succeed or fail independently. -->
<!-- id | outcome (one line) | status: active|deferred | evidence path -->
1. experiencia-cliente | Aplicación web y bot de Telegram permiten acceso al asistente | active | inst.md:13
2. identidad-comercial | Usuarios, empresas, planes, pagos, permisos y suscripciones quedan aislados por cliente | active | inst.md:61
3. api-orquestacion | FastAPI y LangGraph coordinan consultas, validación y streaming | active | inst.md:21
4. ingestion-workers | Celery y Redis procesan documentos, embeddings y construcción del grafo | active | inst.md:39
5. conocimiento-datos | PostgreSQL/pgvector guarda SaaS y vectores; Neo4j guarda relaciones | active | inst.md:29
6. infraestructura-operacion | Coolify despliega contenedores en Contabo con persistencia y backups | active | inst.md:35

## Open assumptions (announced defaults)
<!-- Record any default you adopt instead of asking, so the user can veto it at the gate. -->
<!-- assumption | adopted default | rationale | reversible? -->
- Cumplimiento arquitectónico | La arquitectura será un contrato ejecutable y no solo documentación | Evita que implementadores humanos o LLM omitan componentes silenciosamente | sí
- Evidencia de uso | Cada componente requerirá prueba de integración y telemetría en producción | Una dependencia instalada o desplegada no demuestra uso real | sí

## Findings (cited - path:lines)
- Producto objetivo: asistente GraphRAG empresarial con citas, relaciones y advertencia de insuficiencia de fuente (`inst.md:5`, `inst.md:9`).
- Canales definidos: aplicación web adaptable y bot de Telegram (`inst.md:13`).
- Stack definido: FastAPI/LangChain/LangGraph/LangSmith y Next.js/TypeScript/Tailwind/shadcn (`inst.md:21`, `inst.md:25`).
- Datos definidos a alto nivel: PostgreSQL+pgvector para SaaS y búsqueda semántica; Neo4j para conocimiento (`inst.md:29`, `inst.md:61`).
- Operación definida a alto nivel: Docker Compose/Coolify, Celery/Redis, S3 compatible y backups (`inst.md:35`, `inst.md:39`, `inst.md:43`).
- Graphify no contiene decisiones explícitas sobre identidad, multiempresa, pagos, cuotas, proveedores de IA, retención o recuperación ante degradación (`graphify-out/graph.json`).
- El grafo declara LangGraph, LangChain, LangSmith, pgvector, Neo4j y Celery/Redis en el flujo, pero las relaciones descriptivas no prueban que una futura implementación los invoque realmente (`graphify-out/graph.json`).

## Decisions (with rationale)
- Topología confirmada: seis componentes principales con fronteras independientes.
- Modelo comercial: organizaciones multiusuario; cada empresa es un tenant con propietarios, administradores y miembros.
- Identidad: acceso web mediante email y Google; Telegram se vincula a una identidad existente.
- Cobros iniciales: pagos manuales; un administrador verifica el pago y concede acceso temporal.
- Planes: se diferencian inicialmente solo por el número de consultas mensuales.
- IA: proveedor central financiado y administrado por la plataforma; configuración de modelos bajo control administrativo.
- Privacidad: documentos estrictamente privados por tenant, cifrados, no usados para entrenamiento y exportables/eliminables bajo solicitud.
- Vencimiento: siete días de gracia y luego modo solo lectura; se conservan los datos pero se bloquean consultas y nuevas cargas.
- Cuotas por organización y mes: Gratis 20, Intermedio 500, Plus 1000 consultas.
- Modelos: OpenRouter para generación y OpenAI para embeddings; credenciales administradas centralmente.
- Pago manual: el cliente carga un comprobante; un administrador aprueba, registra la referencia y fija el vencimiento.
- Continuidad: backup externo diario, pérdida máxima objetivo de 24 horas (RPO) y restauración objetivo menor a 8 horas.
- Roles por organización: Propietario gestiona suscripción; Administrador gestiona miembros y fuentes; Miembro consulta.
- Telegram: canal de consulta con citas y estado de cuota; cargas y administración permanecen en la web.
- Fuentes iniciales: PDF, DOCX, TXT y Markdown, con límite de 25 MB por archivo.
- Modelos: un modelo principal de OpenRouter configurable por superadministración y un fallback secundario.
- Retención: conversaciones y auditoría operativa durante 30 días; fuentes se conservan hasta solicitud de eliminación.
- Superadministración: gestiona tenants, planes, pagos, cuotas, modelos y métricas sin leer fuentes privadas; acceso excepcional solo con consentimiento explícito y auditoría.
- Capacidad: 1 GB de fuentes por organización para todos los planes; ampliación manual por superadministración.
- Degradación: el sistema falla de forma transparente, nunca inventa respuestas, limita reintentos y registra el incidente para recuperación posterior.
- Pruebas: TDD para permisos, cuotas, pagos, aislamiento y recuperación; pruebas posteriores de integración, UI y E2E.
- Alta de miembros: invitación por email emitida por Propietario o Administrador, con enlace de expiración y acceso mediante email o Google.
- Enforcement arquitectónico: estricto; CI y despliegue deben bloquearse cuando un componente obligatorio carezca de implementación, prueba o telemetría, salvo ADR aprobado que actualice primero el contrato y Graphify.

## Scope IN
- Arquitectura C4, flujos de ingesta y consulta, multi-tenancy, identidad, pagos, planes/cuotas, IA, seguridad, operación, observabilidad y recuperación.
- Documento arquitectónico fuente, ADRs y actualización verificable del grafo Graphify.
- Matriz requisito→componente→código→prueba→telemetría, reglas de dependencias, pruebas contractuales y gates de CI que detecten componentes omitidos.
- Verificación post-despliegue mediante trazas, métricas y smoke tests que demuestren uso real de cada componente obligatorio.

## Scope OUT (Must NOT have)
- No implementar todavía frontend, backend, workers, bot, bases de datos ni despliegue.
- No inventar decisiones que el propietario no haya confirmado.

## Open questions
- Ninguna decisión bloqueante pendiente. El modelo concreto de OpenRouter queda como configuración de despliegue, no como acoplamiento arquitectónico.

## Approval gate
status: approved
approach: Crear una fuente arquitectónica canónica con C4, flujos, políticas, ADRs y contratos; incorporarla al corpus; reconstruir Graphify en modo deep; verificar que las decisiones sean consultables y que no aparezcan relaciones ambiguas o contradictorias.
next_action: Escribir `.omo/plans/arquitectura-graphrag-saas.md`; la ejecución posterior se inicia separadamente con `$start-work`.
<!-- When exploration is exhausted and unknowns are answered, set status: awaiting-approval. -->
<!-- That durable record is the loop guard: on a later turn read it and resume at the gate instead of re-running exploration. -->
