# Graph Report - proyecto_grahrag  (2026-08-16)

## Corpus Check
- 84 files · ~500,797 words
- Verdict: corpus is large enough that graph structure adds value.

## Summary
- 571 nodes · 836 edges · 65 communities (47 shown, 18 thin omitted)
- Extraction: 86% EXTRACTED · 14% INFERRED · 0% AMBIGUOUS · INFERRED: 118 edges (avg confidence: 0.74)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `1092b46c`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- [[_COMMUNITY_Ingesta y Almacenamiento|Ingesta y Almacenamiento]]
- [[_COMMUNITY_Proveedores de IA y Generación|Proveedores de IA y Generación]]
- [[_COMMUNITY_Community 2|Community 2]]
- [[_COMMUNITY_Community 3|Community 3]]
- [[_COMMUNITY_Community 4|Community 4]]
- [[_COMMUNITY_Community 5|Community 5]]
- [[_COMMUNITY_Community 6|Community 6]]
- [[_COMMUNITY_Community 7|Community 7]]
- [[_COMMUNITY_Community 8|Community 8]]
- [[_COMMUNITY_Community 9|Community 9]]
- [[_COMMUNITY_Community 10|Community 10]]
- [[_COMMUNITY_Community 11|Community 11]]
- [[_COMMUNITY_Community 12|Community 12]]
- [[_COMMUNITY_Community 13|Community 13]]
- [[_COMMUNITY_Community 14|Community 14]]
- [[_COMMUNITY_Community 15|Community 15]]
- [[_COMMUNITY_Community 16|Community 16]]
- [[_COMMUNITY_Community 17|Community 17]]
- [[_COMMUNITY_Community 18|Community 18]]
- [[_COMMUNITY_Community 19|Community 19]]
- [[_COMMUNITY_Community 20|Community 20]]
- [[_COMMUNITY_Community 21|Community 21]]
- [[_COMMUNITY_Community 22|Community 22]]
- [[_COMMUNITY_Community 23|Community 23]]
- [[_COMMUNITY_Community 24|Community 24]]
- [[_COMMUNITY_Community 25|Community 25]]
- [[_COMMUNITY_Community 26|Community 26]]
- [[_COMMUNITY_Community 27|Community 27]]
- [[_COMMUNITY_Community 28|Community 28]]
- [[_COMMUNITY_Community 29|Community 29]]
- [[_COMMUNITY_Community 36|Community 36]]
- [[_COMMUNITY_Community 37|Community 37]]
- [[_COMMUNITY_Community 38|Community 38]]
- [[_COMMUNITY_Community 39|Community 39]]
- [[_COMMUNITY_Community 40|Community 40]]
- [[_COMMUNITY_Community 41|Community 41]]
- [[_COMMUNITY_Community 42|Community 42]]
- [[_COMMUNITY_Community 43|Community 43]]
- [[_COMMUNITY_Community 44|Community 44]]
- [[_COMMUNITY_Community 60|Community 60]]
- [[_COMMUNITY_Community 61|Community 61]]
- [[_COMMUNITY_Community 62|Community 62]]
- [[_COMMUNITY_Community 63|Community 63]]
- [[_COMMUNITY_Community 64|Community 64]]
- [[_COMMUNITY_Community 65|Community 65]]
- [[_COMMUNITY_Community 66|Community 66]]
- [[_COMMUNITY_Community 67|Community 67]]
- [[_COMMUNITY_Community 68|Community 68]]
- [[_COMMUNITY_Community 69|Community 69]]
- [[_COMMUNITY_Community 70|Community 70]]
- [[_COMMUNITY_Community 72|Community 72]]
- [[_COMMUNITY_Community 73|Community 73]]
- [[_COMMUNITY_Community 74|Community 74]]
- [[_COMMUNITY_Community 75|Community 75]]
- [[_COMMUNITY_Community 76|Community 76]]
- [[_COMMUNITY_Community 77|Community 77]]

## God Nodes (most connected - your core abstractions)
1. `Neo4jStore` - 17 edges
2. `get_settings()` - 16 edges
3. `EmailPayload` - 14 edges
4. `extract_semantic_graph_batch()` - 13 edges
5. `OrganizationMember` - 13 edges
6. `Arquitectura — GraphRAG SaaS para Documentación Empresarial` - 13 edges
7. `_make_org()` - 12 edges
8. `index_document()` - 11 edges
9. `run_query()` - 11 edges
10. `check_query_quota()` - 10 edges

## Surprising Connections (you probably didn't know these)
- `test_contract_has_10_components()` --calls--> `load_contract()`  [INFERRED]
  backend/tests/test_contract.py → tools/check_contract.py
- `test_contract_is_strict()` --calls--> `load_contract()`  [INFERRED]
  backend/tests/test_contract.py → tools/check_contract.py
- `test_contract_has_3_gates()` --calls--> `load_contract()`  [INFERRED]
  backend/tests/test_contract.py → tools/check_contract.py
- `test_normalize_semantic_extraction_accepts_provider_entity_aliases()` --calls--> `_normalize_extraction()`  [INFERRED]
  backend/tests/test_graphrag_phase2.py → backend/app/ingestion/entity_extractor.py
- `test_normalize_semantic_extraction_preserves_relation_provenance()` --calls--> `_normalize_extraction()`  [INFERRED]
  backend/tests/test_graphrag_phase2.py → backend/app/ingestion/entity_extractor.py

## Import Cycles
- 1-file cycle: `backend/app/observability/langsmith.py -> backend/app/observability/langsmith.py`

## Hyperedges (group relationships)
- **Flujo de consulta GraphRAG: web/Telegram -> FastAPI -> pgvector -> Neo4j -> LLM -> citas -> LangSmith** — docs_architecture_flujo_consulta, docs_architecture_experiencia_cliente, docs_architecture_api_orquestacion, docs_architecture_conocimiento_datos, docs_architecture_openrouter, architecture_contract_observabilidad_langsmith, architecture_contract_api_orquestacion_langgraph [EXTRACTED 1.00]
- **Flujo de ingesta: upload -> S3 -> Celery -> chunking -> embeddings -> Neo4j** — docs_architecture_flujo_ingesta, docs_architecture_experiencia_cliente, docs_architecture_ingestion_workers, docs_architecture_conocimiento_datos, docs_architecture_s3, docs_architecture_openai_embeddings, architecture_contract_api_orquestacion_langchain [EXTRACTED 1.00]
- **Enforcement estricto: ADR-0005 + contract.yaml gates bloquean componentes sin codigo/prueba/telemetria** — docs_adr_0005_enforcement_arquitectonico_estricto_enforcementestricto, architecture_contract_gate_codigo, architecture_contract_gate_prueba, architecture_contract_gate_telemetria, architecture_contract_experiencia_cliente_web_nextjs, architecture_contract_api_orquestacion_langgraph, architecture_contract_conocimiento_datos_neo4j, architecture_contract_observabilidad_langsmith [EXTRACTED 1.00]

## Communities (65 total, 18 thin omitted)

### Community 0 - "Ingesta y Almacenamiento"
Cohesion: 0.08
Nodes (27): extract_entities(), extract_relations(), _expand(), _generate(), RAGState, Orquestación del flujo de consulta GraphRAG con LangGraph (componente api-orques, Búsqueda semántica en pgvector: embebe la pregunta y recupera fragmentos del ten, Amplía contexto recorriendo entidades relacionadas en Neo4j. (+19 more)

### Community 1 - "Proveedores de IA y Generación"
Cohesion: 0.40
Nodes (4): Answer, Outcome, Q: Por qué el chat mostraba fuente insuficiente aunque el proyecto estaba corriendo, Source Nodes

### Community 2 - "Community 2"
Cohesion: 0.11
Nodes (15): Base, get_db(), Session, Motor y sesión de SQLAlchemy., delete_document_chunks(), EmbeddingRow, Any, Session (+7 more)

### Community 3 - "Community 3"
Cohesion: 0.40
Nodes (4): Answer, Outcome, Q: Por qué la eliminación de documentos no funcionaba después de implementar DELETE, Source Nodes

### Community 4 - "Community 4"
Cohesion: 0.16
Nodes (20): _extract_docx(), extract_pages(), _extract_pdf(), _extract_pdf_pages(), extract_text(), Path, Extracción de texto plano desde PDF, DOCX, TXT y Markdown (ADR fuentes iniciales, Elimina bytes NUL y caracteres de control no imprimibles que PostgreSQL rechaza. (+12 more)

### Community 5 - "Community 5"
Cohesion: 0.40
Nodes (4): Answer, Outcome, Q: Por qué el botón de eliminar no quitaba el documento, Source Nodes

### Community 6 - "Community 6"
Cohesion: 0.15
Nodes (12): Bot de Telegram: canal de consulta del asistente (componente experiencia-cliente, Polling simple para desarrollo. En producción se usa webhook., Procesa un mensaje. `db` es una Session SQLAlchemy., TelegramBot, bind_telegram(), create_link_token(), _is_expired(), datetime (+4 more)

### Community 7 - "Community 7"
Cohesion: 0.40
Nodes (4): Answer, Outcome, Q: Por qué el chat mostraba Failed to fetch al consultar una fuente lista, Source Nodes

### Community 8 - "Community 8"
Cohesion: 0.10
Nodes (38): approve_payment(), ApprovePaymentRequest, list_payments(), list_tenants(), PaymentOut, Organization, Session, User (+30 more)

### Community 9 - "Community 9"
Cohesion: 0.40
Nodes (4): Answer, Outcome, Q: La clave nueva estaba en backend/.env pero el chat seguía usando otra, Source Nodes

### Community 10 - "Community 10"
Cohesion: 0.11
Nodes (38): Invitation, InvitationStatus, Organization, PaymentStatus, PlanType, QueryLog, Modelos de dominio: Organization, User, Invitation, Subscription, PaymentProof,, Token de vinculación de Telegram a una identidad existente (ADR-0007). (+30 more)

### Community 12 - "Community 12"
Cohesion: 0.12
Nodes (16): 10. Estrategia de pruebas del producto, 11. Glosario, 1. C4 Nivel 1 — Contexto del sistema, 2. C4 Nivel 2 — Contenedores, 3. Flujo de ingesta, 4. Flujo de consulta, 5. Contratos de API (REST), 6. Modelo de seguridad (+8 more)

### Community 13 - "Community 13"
Cohesion: 0.21
Nodes (13): Path, Tests del enforcement del contrato (ADR-0005)., gate-codigo: los 10 módulos obligatorios deben existir en el repo real., test_all_obligatory_modules_exist(), test_contract_has_10_components(), test_contract_has_3_gates(), test_contract_is_strict(), check_gate_codigo() (+5 more)

### Community 14 - "Community 14"
Cohesion: 0.09
Nodes (23): generate_invitation_token(), get_current_user(), Organization, Session, User, Dependencias de autenticación y RBAC multi-tenant., require_org_role(), require_superadmin() (+15 more)

### Community 15 - "Community 15"
Cohesion: 0.06
Nodes (38): Embedder, Embeddings vía OpenAI o OpenRouter (ADR-0008).  Prioridad: si OPENAI_API_KEY exi, _batch_prompt(), _coerce_provider_payload(), create_semantic_client(), extract_semantic_graph(), extract_semantic_graph_batch(), _is_authentication_error() (+30 more)

### Community 16 - "Community 16"
Cohesion: 0.13
Nodes (13): get_settings(), Configuración central del backend (Pydantic Settings)., Settings, LangSmithTracer, Integración con LangSmith: trazabilidad y telemetría (componente observabilidad., Registra una traza de consulta en LangSmith. No-op si LangSmith no está configur, EmailPayload, EmailService (+5 more)

### Community 17 - "Community 17"
Cohesion: 0.35
Nodes (10): Session, TestClient, Tests de auth y RBAC multi-tenant (ADR-0001): 401 sin token, roles, aislamiento., _seed(), test_auth_me_requires_token(), test_create_organization_and_list_members(), test_foreign_member_blocked(), test_google_login_creates_user_and_returns_token() (+2 more)

### Community 18 - "Community 18"
Cohesion: 0.40
Nodes (4): Answer, Outcome, Q: Por qué los PDFs grandes quedan en Falló sin detalle, Source Nodes

### Community 19 - "Community 19"
Cohesion: 0.40
Nodes (4): Answer, Outcome, Q: ¿Cómo convertir el RAG vectorial con Neo4j en un GraphRAG fuerte?, Source Nodes

### Community 20 - "Community 20"
Cohesion: 0.29
Nodes (6): ADR-0001: Multi-tenancy por organización, Alternativas consideradas, Consecuencias, Contexto, Decisión, Estado: Aceptado

### Community 21 - "Community 21"
Cohesion: 0.29
Nodes (6): ADR-0002: Pagos manuales con comprobante, Alternativas consideradas, Consecuencias, Contexto, Decisión, Estado: Aceptado

### Community 22 - "Community 22"
Cohesion: 0.29
Nodes (6): ADR-0003: Proveedor central de IA, Alternativas consideradas, Consecuencias, Contexto, Decisión, Estado: Aceptado

### Community 23 - "Community 23"
Cohesion: 0.29
Nodes (6): ADR-0004: Separación PostgreSQL/pgvector y Neo4j, Alternativas consideradas, Consecuencias, Contexto, Decisión, Estado: Aceptado

### Community 24 - "Community 24"
Cohesion: 0.29
Nodes (6): ADR-0005: Enforcement arquitectónico estricto, Alternativas consideradas, Consecuencias, Contexto, Decisión, Estado: Aceptado

### Community 25 - "Community 25"
Cohesion: 0.29
Nodes (6): ADR-0006: Retención de datos 30 días, Alternativas consideradas, Consecuencias, Contexto, Decisión, Estado: Aceptado

### Community 26 - "Community 26"
Cohesion: 0.29
Nodes (6): ADR-0007: Canales web y Telegram, Alternativas consideradas, Consecuencias, Contexto, Decisión, Estado: Aceptado

### Community 27 - "Community 27"
Cohesion: 0.29
Nodes (6): ADR-0008: Modelos OpenRouter + OpenAI Embeddings, Alternativas consideradas, Consecuencias, Contexto, Decisión, Estado: Aceptado

### Community 29 - "Community 29"
Cohesion: 0.10
Nodes (14): Message, Props, Props, api, ApiError, getToken(), request(), DocumentItem (+6 more)

### Community 36 - "Community 36"
Cohesion: 0.40
Nodes (4): Answer, Outcome, Q: Quitar la cuota de 20 consultas del plan básico durante pruebas, Source Nodes

### Community 37 - "Community 37"
Cohesion: 0.40
Nodes (4): Answer, Outcome, Q: OpenRouter mostraba clave inválida aunque backend/.env tenía una clave válida, Source Nodes

### Community 39 - "Community 39"
Cohesion: 0.40
Nodes (4): Answer, Outcome, Q: Por qué los documentos grandes fallaban y la interfaz mostraba etapa desconocida, Source Nodes

### Community 40 - "Community 40"
Cohesion: 0.40
Nodes (4): Answer, Outcome, Q: Consultar a un LLM superior sobre cómo hacer más eficiente y rápida la carga de fuentes en este GraphRAG, Source Nodes

### Community 41 - "Community 41"
Cohesion: 0.12
Nodes (15): Any, delete_document(), DocumentOut, list_documents(), Organization, Session, Rutas de documentos: subida, listado y eliminación (multi-tenant, ADR-0001)., upload_document() (+7 more)

### Community 42 - "Community 42"
Cohesion: 0.50
Nodes (3): Answer, Outcome, Q: Optimizar extracción semántica de la ingesta

### Community 43 - "Community 43"
Cohesion: 0.40
Nodes (4): Answer, Outcome, Q: Por que documentos largos fallaban al escribir en Neo4j, Source Nodes

### Community 72 - "Community 72"
Cohesion: 0.10
Nodes (27): google_oauth_token(), me(), Session, User, Rutas de autenticación: magic-link por email + esqueleto Google OAuth., Solicita un enlace de acceso por email. Siempre responde 200 para no filtrar ema, Valida el token del magic-link y devuelve el access token de sesión., Esqueleto Google OAuth: en fase-producción se valida el id_token de Google. (+19 more)

### Community 73 - "Community 73"
Cohesion: 0.40
Nodes (3): geistMono, geistSans, metadata

### Community 75 - "Community 75"
Cohesion: 0.50
Nodes (3): Deploy on Vercel, Getting Started, Learn More

## Knowledge Gaps
- **110 isolated node(s):** `PaymentStatus`, `InvitationStatus`, `Props`, `User`, `Invitation` (+105 more)
  These have ≤1 connection - possible missing edges or undocumented components.
- **18 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `get_settings()` connect `Community 16` to `Ingesta y Almacenamiento`, `Community 2`, `Community 6`, `Community 72`, `Community 41`, `Community 10`, `Community 14`, `Community 15`?**
  _High betweenness centrality (0.132) - this node is a cross-community bridge._
- **Why does `Neo4jStore` connect `Community 41` to `Ingesta y Almacenamiento`, `Community 15`?**
  _High betweenness centrality (0.074) - this node is a cross-community bridge._
- **Why does `OrganizationMember` connect `Community 8` to `Community 41`, `Community 10`, `Community 14`, `Community 17`?**
  _High betweenness centrality (0.070) - this node is a cross-community bridge._
- **Are the 7 inferred relationships involving `Neo4jStore` (e.g. with `delete_document()` and `DocumentOut`) actually correct?**
  _`Neo4jStore` has 7 INFERRED edges - model-reasoned connections that need verification._
- **Are the 14 inferred relationships involving `get_settings()` (e.g. with `upload_document()` and `.__init__()`) actually correct?**
  _`get_settings()` has 14 INFERRED edges - model-reasoned connections that need verification._
- **Are the 10 inferred relationships involving `EmailPayload` (e.g. with `request_magic_link()` and `invite_member()`) actually correct?**
  _`EmailPayload` has 10 INFERRED edges - model-reasoned connections that need verification._
- **Are the 3 inferred relationships involving `extract_semantic_graph_batch()` (e.g. with `get_settings()` and `_extract_semantic_batches()`) actually correct?**
  _`extract_semantic_graph_batch()` has 3 INFERRED edges - model-reasoned connections that need verification._