# Arquitectura — GraphRAG SaaS para Documentación Empresarial

## Resumen ejecutivo

Plataforma SaaS que permite a empresas cargar documentación interna (manuales, normativas, procedimientos) y consultarla mediante un asistente GraphRAG. El asistente responde con citas verificables, muestra relaciones entre conceptos y **advierte explícitamente cuando la fuente no contiene la respuesta**. El servicio se comercializa mediante suscripciones mensuales con tres planes, se accede desde aplicación web y bot de Telegram, y se despliega en un VPS de Contabo administrado con Coolify.

## 1. C4 Nivel 1 — Contexto del sistema

### Actores

| Actor | Descripción |
| --- | --- |
| **Propietario de organización** | Gestiona la suscripción de su empresa y sus datos de facturación. |
| **Administrador de organización** | Gestiona miembros e invitaciones, y las fuentes documentales del tenant. |
| **Miembro de organización** | Consulta el asistente usando las fuentes de su organización. |
| **Superadministrador de plataforma** | Opera la plataforma completa: tenants, planes, pagos, cuotas, modelos y métricas. No lee fuentes privadas salvo consentimiento explícito auditado. |

### Sistemas externos

| Sistema | Uso |
| --- | --- |
| OpenRouter | Generación de respuestas mediante un modelo principal configurable y un fallback secundario. |
| OpenAI Embeddings | Vectorización de fragmentos para búsqueda semántica. |
| Telegram | Canal de consulta del asistente. |
| Email / SMTP | Envío de invitaciones y notificaciones. |
| S3-compatible | Almacenamiento de documentos originales y backups externos. |
| Pagos manuales | Los clientes cargan comprobantes; el superadministrador los aprueba offline. |

## 2. C4 Nivel 2 — Contenedores

El sistema se compone de **seis contenedores** desplegados como contenedores Docker independientes administrados por Coolify:

| Contenedor | Responsabilidad |
| --- | --- |
| **experiencia-cliente** | Frontend Next.js (TypeScript, Tailwind, shadcn/ui) + bot de Telegram. Web para gestión; Telegram solo consulta. |
| **identidad-comercial** | Autenticación, organizaciones, miembros, roles, suscripciones, comprobantes de pago y límites. Base: PostgreSQL. |
| **api-orquestacion** | API FastAPI que coordina consultas con LangGraph: recuperación, validación, generación con citas y streaming. Observabilidad con LangSmith. |
| **ingestion-workers** | Celery + Redis: procesamiento de documentos, fragmentación, embeddings y construcción del grafo. |
| **conocimiento-datos** | PostgreSQL + pgvector (SaaS, usuarios, conversaciones, embeddings) y Neo4j (entidades y relaciones GraphRAG). |
| **infraestructura-operacion** | Coolify + Docker Compose en Contabo, volúmenes persistentes, S3-compatible y backups diarios. |

## 3. Flujo de ingesta

```
Empresa (admin) sube documento (PDF/DOCX/TXT/MD, máx. 25 MB)
    → S3-compatible guarda el original
    → Celery (vía Redis) encola tarea de indexación
    → LangChain fragmenta el documento
    → OpenAI Embeddings vectoriza cada fragmento
    → pgvector almacena los fragmentos
    → Extracción de entidades y relaciones → Neo4j
    → Verificación de cuota de almacenamiento (1 GB por organización)
```

## 4. Flujo de consulta

```
Usuario (web o Telegram) formula pregunta
    → FastAPI autentica y valida rol + cuota (20/500/1000 consultas/mes)
    → LangGraph coordina:
        (a) pgvector recupera fragmentos semánticamente similares
        (b) Neo4j amplía el contexto recorriendo entidades y relaciones
        (c) Validación: ¿la fuente contiene la respuesta?
        (d) LLM (OpenRouter) genera respuesta con citas
    → LangSmith registra trazas, calidad, errores y consumo
    → Respuesta en streaming con citas; si falta fuente → advertencia explícita
```

## 5. Contratos de API (REST)

| Método | Ruta | Rol | Descripción |
| --- | --- | --- | --- |
| POST | `/auth/email` | público | Solicitar código/enlace de acceso por email |
| POST | `/auth/google` | público | Autenticación con Google OAuth |
| POST | `/auth/telegram/link` | autenticado | Vincular cuenta de Telegram |
| GET | `/organizations` | autenticado | Listar organizaciones del usuario |
| POST | `/organizations` | autenticado | Crear organización (el creador es Propietario) |
| POST | `/organizations/{id}/invitations` | Propietario/Admin | Invitar miembro por email (enlace con expiración) |
| GET | `/organizations/{id}/members` | Propietario/Admin | Listar miembros |
| DELETE | `/organizations/{id}/members/{uid}` | Propietario | Quitar miembro |
| POST | `/organizations/{id}/documents` | Propietario/Admin | Subir documento (máx. 25 MB, 1 GB total) |
| GET | `/organizations/{id}/documents` | cualquier miembro | Listar documentos del tenant |
| DELETE | `/organizations/{id}/documents/{did}` | Propietario/Admin | Eliminar documento (y su indexación) |
| POST | `/organizations/{id}/queries` | cualquier miembro | Ejecutar consulta GraphRAG (descuenta cuota) |
| GET | `/organizations/{id}/quota` | cualquier miembro | Estado de cuota de consultas y almacenamiento |
| POST | `/organizations/{id}/subscriptions/payment-proof` | Propietario | Cargar comprobante de pago |
| GET | `/admin/tenants` | Superadmin | Listar organizaciones |
| GET | `/admin/payments` | Superadmin | Listar comprobantes pendientes |
| POST | `/admin/payments/{pid}/approve` | Superadmin | Aprobar/rechazar comprobante (fija vencimiento) |
| PUT | `/admin/models` | Superadmin | Configurar modelo principal y fallback de OpenRouter |
| GET | `/admin/metrics` | Superadmin | Métricas de uso, costes y errores (LangSmith) |

## 6. Modelo de seguridad

- **Aislamiento multi-tenant**: toda tabla de negocio contiene `organization_id`; todas las consultas de datos se filtran por él.
- **Autenticación**: email (enlace/código) o Google OAuth; Telegram se vincula a una identidad existente.
- **Roles**: Propietario (suscripción), Administrador (miembros y fuentes), Miembro (consulta).
- **Autorización**: middleware valida rol por endpoint según la tabla de contratos.
- **Invitaciones**: enlace por email con expiración; el invitado accede con email o Google.
- **Superadmin**: no lee fuentes ni conversaciones privadas; cualquier acceso excepcional requiere consentimiento explícito y queda auditado.
- **Cifrado**: en tránsito (TLS) y en reposo (volúmenes cifrados).
- **Tokens**: JWT con expiración; sin secretos en código fuente.

## 7. Planes y cuotas

| Plan | Consultas/mes (por organización) | Almacenamiento | Funciones |
| --- | --- | --- | --- |
| Gratis | 20 | 1 GB | Web + Telegram (solo consulta) |
| Intermedio | 500 | 1 GB | Web + Telegram (solo consulta) |
| Plus | 1000 | 1 GB | Web + Telegram (solo consulta) |

> Nota: los planes se diferencian **solo** por el número de consultas mensuales; la capacidad de almacenamiento es común (1 GB) y ampliable manualmente por el superadministrador.

### Ciclo de vida de la suscripción manual

```
Cliente (Propietario) carga comprobante
    → Superadmin aprueba/rechaza (registra referencia y fecha de vencimiento)
    → Acceso activo hasta el vencimiento
    → 7 días de gracia
    → Modo solo lectura: sin consultas ni cargas; datos conservados
    → Renovación: nuevo comprobante aprobado
```

## 8. Política de datos

- **Privacidad**: documentos estrictamente privados por tenant; sin entrenamiento con datos de clientes.
- **Retención**: conversaciones y auditoría operativa durante **30 días**; fuentes documentales se conservan hasta que la organización solicite su eliminación.
- **Exportación y borrado**: la organización puede solicitar exportación o eliminación completa de sus datos.
- **Backups**: copia externa diaria (S3-compatible); **RPO 24 horas**, **RTO menor a 8 horas**.

## 9. Degradación y fallos

- **Principio**: fallar con transparencia; nunca inventar respuestas.
- Si el proveedor de IA, Neo4j o los workers fallan: reintentos limitados, mensaje claro al usuario, trazabilidad del incidente (LangSmith) y recuperación posterior.
- No se degrada silenciosamente a respuestas incompletas sin advertirlo.

## 10. Estrategia de pruebas del producto

- **TDD** en lógica crítica: permisos, cuotas, pagos, aislamiento multi-tenant y recuperación.
- **Tests después** para integración, UI y E2E.
- El contrato arquitectónico (ADR-0005, `architecture/contract.yaml`) exige que cada componente obligatorio tenga código, prueba y telemetría; el CI bloquea si falta alguno.

## 11. Glosario

| Término | Definición |
| --- | --- |
| Tenant | Organización cliente; unidad de aislamiento de datos. |
| GraphRAG | Recuperación aumentada por grafo: combina búsqueda semántica (pgvector) con recorrido de relaciones (Neo4j). |
| RPO | Pérdida máxima de datos aceptable tras un fallo. |
| RTO | Tiempo máximo objetivo para restaurar el servicio. |
| BYOK | Traer tu propia clave (no aplica: proveedor central). |
