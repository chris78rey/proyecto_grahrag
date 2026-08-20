# Graph Report - proyecto_grahrag  (2026-08-19)

## Corpus Check
- 87 files · ~501,251 words
- Verdict: corpus is large enough that graph structure adds value.

## Summary
- 621 nodes · 905 edges · 68 communities (53 shown, 15 thin omitted)
- Extraction: 84% EXTRACTED · 16% INFERRED · 0% AMBIGUOUS · INFERRED: 145 edges (avg confidence: 0.72)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `70419fdc`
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
- [[_COMMUNITY_Community 45|Community 45]]
- [[_COMMUNITY_Community 46|Community 46]]
- [[_COMMUNITY_Community 47|Community 47]]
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
1. `Base` - 17 edges
2. `Neo4jStore` - 17 edges
3. `get_settings()` - 16 edges
4. `index_document()` - 15 edges
5. `EmailPayload` - 14 edges
6. `extract_semantic_graph_batch()` - 13 edges
7. `OrganizationMember` - 13 edges
8. `Arquitectura — GraphRAG SaaS para Documentación Empresarial` - 13 edges
9. `_make_org()` - 12 edges
10. `run_query()` - 11 edges

## Surprising Connections (you probably didn't know these)
- `test_contract_has_10_components()` --calls--> `load_contract()`  [INFERRED]
  backend/tests/test_contract.py → tools/check_contract.py
- `test_contract_is_strict()` --calls--> `load_contract()`  [INFERRED]
  backend/tests/test_contract.py → tools/check_contract.py
- `test_contract_has_3_gates()` --calls--> `load_contract()`  [INFERRED]
  backend/tests/test_contract.py → tools/check_contract.py
- `invite_member()` --calls--> `generate_invitation_token()`  [INFERRED]
  backend/app/api/routes/organizations.py → backend/app/api/deps.py
- `test_normalize_semantic_extraction_accepts_provider_entity_aliases()` --calls--> `_normalize_extraction()`  [INFERRED]
  backend/tests/test_graphrag_phase2.py → backend/app/ingestion/entity_extractor.py

## Import Cycles
- 1-file cycle: `backend/app/observability/langsmith.py -> backend/app/observability/langsmith.py`

## Hyperedges (group relationships)
- **Flujo de consulta GraphRAG: web/Telegram -> FastAPI -> pgvector -> Neo4j -> LLM -> citas -> LangSmith** — docs_architecture_flujo_consulta, docs_architecture_experiencia_cliente, docs_architecture_api_orquestacion, docs_architecture_conocimiento_datos, docs_architecture_openrouter, architecture_contract_observabilidad_langsmith, architecture_contract_api_orquestacion_langgraph [EXTRACTED 1.00]
- **Flujo de ingesta: upload -> S3 -> Celery -> chunking -> embeddings -> Neo4j** — docs_architecture_flujo_ingesta, docs_architecture_experiencia_cliente, docs_architecture_ingestion_workers, docs_architecture_conocimiento_datos, docs_architecture_s3, docs_architecture_openai_embeddings, architecture_contract_api_orquestacion_langchain [EXTRACTED 1.00]
- **Enforcement estricto: ADR-0005 + contract.yaml gates bloquean componentes sin codigo/prueba/telemetria** — docs_adr_0005_enforcement_arquitectonico_estricto_enforcementestricto, architecture_contract_gate_codigo, architecture_contract_gate_prueba, architecture_contract_gate_telemetria, architecture_contract_experiencia_cliente_web_nextjs, architecture_contract_api_orquestacion_langgraph, architecture_contract_conocimiento_datos_neo4j, architecture_contract_observabilidad_langsmith [EXTRACTED 1.00]

## Communities (68 total, 15 thin omitted)

### Community 0 - "Ingesta y Almacenamiento"
Cohesion: 0.08
Nodes (37): Embedder, Embeddings vía OpenAI o OpenRouter (ADR-0008).  Prioridad: si OPENAI_API_KEY exi, _batch_prompt(), _coerce_provider_payload(), create_semantic_client(), extract_entities(), extract_semantic_graph(), extract_semantic_graph_batch() (+29 more)

### Community 1 - "Proveedores de IA y Generación"
Cohesion: 0.40
Nodes (4): Answer, Outcome, Q: Por qué el chat mostraba fuente insuficiente aunque el proyecto estaba corriendo, Source Nodes

### Community 2 - "Community 2"
Cohesion: 0.15
Nodes (14): delete_document(), DocumentOut, list_documents(), Organization, Session, User, Rutas de documentos: subida, listado y eliminación (multi-tenant, ADR-0001)., upload_document() (+6 more)

### Community 3 - "Community 3"
Cohesion: 0.40
Nodes (4): Answer, Outcome, Q: Por qué la eliminación de documentos no funcionaba después de implementar DELETE, Source Nodes

### Community 4 - "Community 4"
Cohesion: 0.20
Nodes (16): _extract_docx(), extract_pages(), _extract_pdf(), _extract_pdf_pages(), extract_text(), Path, Extracción de texto plano desde PDF, DOCX, TXT y Markdown (ADR fuentes iniciales, Elimina bytes NUL y caracteres de control no imprimibles que PostgreSQL rechaza. (+8 more)

### Community 5 - "Community 5"
Cohesion: 0.40
Nodes (4): Answer, Outcome, Q: Por qué el botón de eliminar no quitaba el documento, Source Nodes

### Community 6 - "Community 6"
Cohesion: 0.08
Nodes (21): Bot de Telegram: canal de consulta del asistente (componente experiencia-cliente, Polling simple para desarrollo. En producción se usa webhook., Procesa un mensaje. `db` es una Session SQLAlchemy., TelegramBot, extract_relations(), run_query_flow(), Path, Tests de la Fase 2: extracción de texto, entidades, y flujo LangGraph (con mocks (+13 more)

### Community 7 - "Community 7"
Cohesion: 0.40
Nodes (4): Answer, Outcome, Q: Por qué el chat mostraba Failed to fetch al consultar una fuente lista, Source Nodes

### Community 8 - "Community 8"
Cohesion: 0.09
Nodes (38): accept_invitation(), InvitationOrgOut, Session, User, Rutas de invitaciones (sin prefijo): aceptación por token con expiración., Acepta una invitación: crea la membresía y marca la invitación como aceptada., create_organization(), invite_member() (+30 more)

### Community 9 - "Community 9"
Cohesion: 0.40
Nodes (4): Answer, Outcome, Q: La clave nueva estaba en backend/.env pero el chat seguía usando otra, Source Nodes

### Community 10 - "Community 10"
Cohesion: 0.19
Nodes (24): QueryLog, can_query(), check_query_quota(), check_storage_quota(), plan_quota(), Organization, Session, queries_used_this_month() (+16 more)

### Community 11 - "Community 11"
Cohesion: 0.14
Nodes (20): Base, get_db(), Session, Motor y sesión de SQLAlchemy., Invitation, InvitationStatus, Organization, OrgRole (+12 more)

### Community 12 - "Community 12"
Cohesion: 0.12
Nodes (16): 10. Estrategia de pruebas del producto, 11. Glosario, 1. C4 Nivel 1 — Contexto del sistema, 2. C4 Nivel 2 — Contenedores, 3. Flujo de ingesta, 4. Flujo de consulta, 5. Contratos de API (REST), 6. Modelo de seguridad (+8 more)

### Community 13 - "Community 13"
Cohesion: 0.21
Nodes (13): Path, Tests del enforcement del contrato (ADR-0005)., gate-codigo: los 10 módulos obligatorios deben existir en el repo real., test_all_obligatory_modules_exist(), test_contract_has_10_components(), test_contract_has_3_gates(), test_contract_is_strict(), check_gate_codigo() (+5 more)

### Community 14 - "Community 14"
Cohesion: 0.10
Nodes (19): generate_invitation_token(), get_current_user(), Organization, Session, User, Dependencias de autenticación y RBAC multi-tenant., require_org_role(), require_superadmin() (+11 more)

### Community 15 - "Community 15"
Cohesion: 0.10
Nodes (21): Chunker, DocumentChunk, Carga y fragmentación de documentos con LangChain (componente api-orquestacion.l, Fragmenta páginas y conserva la página de origen de cada chunk., delete_document_chunks(), EmbeddingRow, Any, Session (+13 more)

### Community 16 - "Community 16"
Cohesion: 0.06
Nodes (35): 10.1. Vías disponibles, 10.2. Protección disponible, 10. Denuncia y protección del denunciante, 1.1. Finalidad y etapas, 1.2. Caducidad de las actuaciones previas, 1.3. Derechos adicionales, 1. Procedimiento completo de actuaciones previas: artículo 178 del COA, 2.1. Sanciones (+27 more)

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
Cohesion: 0.11
Nodes (14): Message, Props, Props, api, ApiError, getToken(), request(), DocumentItem (+6 more)

### Community 36 - "Community 36"
Cohesion: 0.40
Nodes (4): Answer, Outcome, Q: Quitar la cuota de 20 consultas del plan básico durante pruebas, Source Nodes

### Community 37 - "Community 37"
Cohesion: 0.40
Nodes (4): Answer, Outcome, Q: OpenRouter mostraba clave inválida aunque backend/.env tenía una clave válida, Source Nodes

### Community 38 - "Community 38"
Cohesion: 0.27
Nodes (10): approve_payment(), ApprovePaymentRequest, list_payments(), list_tenants(), PaymentOut, Organization, Session, User (+2 more)

### Community 39 - "Community 39"
Cohesion: 0.40
Nodes (4): Answer, Outcome, Q: Por qué los documentos grandes fallaban y la interfaz mostraba etapa desconocida, Source Nodes

### Community 40 - "Community 40"
Cohesion: 0.40
Nodes (4): Answer, Outcome, Q: Consultar a un LLM superior sobre cómo hacer más eficiente y rápida la carga de fuentes en este GraphRAG, Source Nodes

### Community 41 - "Community 41"
Cohesion: 0.21
Nodes (4): Neo4jStore, Any, Acceso a Neo4j: entidades, relaciones y procedencia GraphRAG., Guarda el grafo por lotes, preservando evidencia exacta por relación.

### Community 42 - "Community 42"
Cohesion: 0.50
Nodes (3): Answer, Outcome, Q: Optimizar extracción semántica de la ingesta

### Community 43 - "Community 43"
Cohesion: 0.40
Nodes (4): Answer, Outcome, Q: Por que documentos largos fallaban al escribir en Neo4j, Source Nodes

### Community 44 - "Community 44"
Cohesion: 0.36
Nodes (9): bind_telegram(), create_link_token(), _is_expired(), datetime, Session, User, Vinculación de Telegram a identidad existente vía token (ADR-0007).  Flujo: el u, _utcnow() (+1 more)

### Community 45 - "Community 45"
Cohesion: 0.40
Nodes (4): Answer, Outcome, Q: El frontend muestra Failed to fetch al consultar GraphRAG con Docker Compose, Source Nodes

### Community 46 - "Community 46"
Cohesion: 0.40
Nodes (4): Answer, Outcome, Q: backend/.env contiene OPENROUTER_API_KEY pero el backend Docker no tiene credenciales, Source Nodes

### Community 47 - "Community 47"
Cohesion: 0.40
Nodes (4): Answer, Outcome, Q: La consulta GraphRAG falla con KeyError name al expandir evidencia Neo4j, Source Nodes

### Community 72 - "Community 72"
Cohesion: 0.08
Nodes (34): google_oauth_token(), me(), Session, User, Rutas de autenticación: magic-link por email + esqueleto Google OAuth., Solicita un enlace de acceso por email. Siempre responde 200 para no filtrar ema, Valida el token del magic-link y devuelve el access token de sesión., Esqueleto Google OAuth: en fase-producción se valida el id_token de Google. (+26 more)

### Community 73 - "Community 73"
Cohesion: 0.40
Nodes (3): geistMono, geistSans, metadata

### Community 75 - "Community 75"
Cohesion: 0.50
Nodes (3): Deploy on Vercel, Getting Started, Learn More

## Knowledge Gaps
- **143 isolated node(s):** `grahrag-backend`, `geistSans`, `geistMono`, `metadata`, `Props` (+138 more)
  These have ≤1 connection - possible missing edges or undocumented components.
- **15 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `get_settings()` connect `Community 72` to `Ingesta y Almacenamiento`, `Community 2`, `Community 6`, `Community 41`, `Community 10`, `Community 14`?**
  _High betweenness centrality (0.089) - this node is a cross-community bridge._
- **Why does `OrganizationMember` connect `Community 8` to `Community 17`, `Community 2`, `Community 11`, `Community 14`?**
  _High betweenness centrality (0.061) - this node is a cross-community bridge._
- **Why does `index_document()` connect `Community 15` to `Ingesta y Almacenamiento`, `Community 41`, `Community 2`, `Community 4`?**
  _High betweenness centrality (0.052) - this node is a cross-community bridge._
- **Are the 15 inferred relationships involving `Base` (e.g. with `Document` and `Invitation`) actually correct?**
  _`Base` has 15 INFERRED edges - model-reasoned connections that need verification._
- **Are the 7 inferred relationships involving `Neo4jStore` (e.g. with `delete_document()` and `DocumentOut`) actually correct?**
  _`Neo4jStore` has 7 INFERRED edges - model-reasoned connections that need verification._
- **Are the 14 inferred relationships involving `get_settings()` (e.g. with `upload_document()` and `.__init__()`) actually correct?**
  _`get_settings()` has 14 INFERRED edges - model-reasoned connections that need verification._
- **Are the 9 inferred relationships involving `index_document()` (e.g. with `Embedder` and `create_semantic_client()`) actually correct?**
  _`index_document()` has 9 INFERRED edges - model-reasoned connections that need verification._