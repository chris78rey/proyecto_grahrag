## 46f574096a75eb45911ae39fd8f8b84ed95deb72 - 2026-08-15T12:34:18-05:00

**docs: add GraphRAG SaaS implementation plan**

Concrete work plan derived from the approved architecture: ordered waves for foundation, ingestion, retrieval, billing, Telegram bot and admin panel, with verification gates per wave.

Ultraworked with [Sisyphus](https://github.com/code-yeongyu/oh-my-openagent)

Co-authored-by: Sisyphus <clio-agent@sisyphuslabs.ai>

Files changed: 1

```
.omo/plans/arquitectura-graphrag-saas.md | 60 ++++++++++++++++++++++++++++++++
 1 file changed, 60 insertions(+)
```

## 6691a55d2ba3dd074eea8b7be2b5202d8478bb84 - 2026-08-15T12:34:12-05:00

**docs: add GraphRAG SaaS architecture draft**

Approved architecture draft covering service decomposition (FastAPI, Next.js, worker, Telegram bot), data layer (PostgreSQL + pgvector, Neo4j), async processing (Celery + Redis) and deployment topology on Contabo/Coolify.

Ultraworked with [Sisyphus](https://github.com/code-yeongyu/oh-my-openagent)

Co-authored-by: Sisyphus <clio-agent@sisyphuslabs.ai>

Files changed: 1

```
.omo/drafts/arquitectura-graphrag-saas.md | 80 +++++++++++++++++++++++++++++++
 1 file changed, 80 insertions(+)
```

## 98f1d7d46f367b4308228074c26c39bca6d3a411 - 2026-08-15T12:34:04-05:00

**chore: bootstrap repository with project brief and gitignore**

Initial commit containing the original product brief (GraphRAG SaaS on FastAPI + LangChain + LangGraph + LangSmith, Next.js frontend, PostgreSQL/pgvector + Neo4j, deployed on Contabo/Coolify) and a baseline .gitignore that excludes tool-generated caches (.codegraph/, graphify-out/) and session metadata (.omo/run-continuation/).

Ultraworked with [Sisyphus](https://github.com/code-yeongyu/oh-my-openagent)

Co-authored-by: Sisyphus <clio-agent@sisyphuslabs.ai>

Files changed: 2

```
.gitignore |  49 ++++++++++++++++++++
 inst.md    | 151 +++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++
 2 files changed, 200 insertions(+)
```

## ab4a72e8a5b481e37cce9273a2a948f7e33099ab — 2026-08-15T17:50:19Z

**chore: wire graphify as project knowledge graph with git-aware change tracking**

- AGENTS.md: agent instructions for graphify, git status/diff validation,
  and lessons-learned workflow (memory + reflect)
- .graphify/CHANGES.md: per-commit change log backfilled from git history,
  auto-extended by post-commit hook (uses 'git diff HEAD~1 HEAD' as truth)
- .graphify/MEMORY-TEMPLATE.md: schema for save-result entries
- .opencode/: graphify tool.execute.before plugin (queries graph before
  every tool call) + opencode.json registration
- post-commit hook: installed via 'graphify hook install', extended to
  append structured entries to .graphify/CHANGES.md; hook also auto-runs
  'graphify reflect' to consolidate graphify-out/memory/ into LESSONS.md
- .agents/skills/i-have-adhd/: project-local ADHD output style
- skills-lock.json: lockfile for project skills

Files changed: 7

```
 .agents/skills/i-have-adhd/SKILL.md           | 140 ++++++++++++++++++++++++++
 .agents/skills/i-have-adhd/agents/gemini.toml |  24 +++++
 .agents/skills/i-have-adhd/agents/openai.yaml |   7 ++
 .graphify/CHANGES.md                          |  52 ++++++++++
 .graphify/MEMORY-TEMPLATE.md                  |  58 +++++++++++
 .opencode/opencode.json                       |   5 +
 .opencode/plugins/graphify.js                 |  28 ++++++
 AGENTS.md                                     |  85 ++++++++++++++++
 skills-lock.json                              |  11 ++
 9 files changed, 410 insertions(+)
```

## e2cfffbe527697fd9486a884b3ce7c3d783348f6 — 2026-08-15T18:01:10Z

**docs: add curated architecture ontology (9 communities + relationships + design rationale)**

- .graphify/COMMUNITIES.json: 9 domain-level Spanish community labels
  curated by hand, complementary to the 33 micro-clusters auto-detected
  by graphify in graphify-out/.graphify_labels.json
- .graphify/ARCHITECTURE.md: curated analysis with 4 sections
  * Estado arquitectónico (current state vs declared contracts)
  * Relaciones dinámicas inferidas (12 runtime edges)
  * Relaciones semánticamente similares (9 cross-cutting equivalences)
  * Relaciones conceptuales (38 product + Graphify relationships)
  * Razones de diseño (# WHY, 14 entries)
- AGENTS.md: new section 'Arquitectura curada (alto nivel)' tells agents
  to read .graphify/ARCHITECTURE.md for product-architecture questions
  and graphify path/query for code-level questions
- .graphify/CHANGES.md: carries the entry that the post-commit hook
  wrote for the previous commit (ab4a72e)

Files changed: 1

```
 .graphify/ARCHITECTURE.md  | 109 +++++++++++++++++++++++++++++++++++++++++++++
 .graphify/CHANGES.md       |  32 +++++++++++++
 .graphify/COMMUNITIES.json |  11 +++++
 AGENTS.md                  |   9 ++++
 4 files changed, 161 insertions(+)
```

## 23476019aba4fef0d8960327f79f922e1b3ea7b0 — 2026-08-15T20:02:02Z

**docs: commit architecture phase outputs (architecture.md + 8 ADRs + contract.yaml)**

Phase 1 outputs from .omo/plans/arquitectura-graphrag-saas.md, all marked
[x] in the plan but never committed to git:

- docs/architecture.md: canonical C4 architecture (context + containers)
  covering the 6 components (experiencia-cliente, identidad-comercial,
  api-orquestacion, ingestion-workers, conocimiento-datos, infraestructura)
  with multi-tenant model, plan quotas (20/500/1000), manual payment flow
  with 7-day grace, retention policy (30d conversations, RPO 24h, RTO <8h)

- docs/adr/0001-0008.md: 8 architecture decision records
  * 0001: multi-tenancy por organización
  * 0002: pagos manuales con comprobante (sin Stripe)
  * 0003: proveedor central de IA (OpenRouter)
  * 0004: separación PostgreSQL/pgvector vs Neo4j
  * 0005: enforcement arquitectónico estricto (contract.yaml + CI gates)
  * 0006: retención de datos 30 días
  * 0007: canales Web y Telegram
  * 0008: modelos OpenRouter + OpenAI embeddings

- architecture/contract.yaml: machine-readable contract mapping each of
  the 10 mandatory components to expected module + mandatory test +
  production metric, with 3 CI gates (ADR-0005 enforcement)

- .omo/plans/arquitectura-graphrag-saas.md: TL;DR and details filled in
  (placeholders replaced with actual plan content)

- .graphify/CHANGES.md: carries the entry the post-commit hook wrote
  for the previous commit (e2cfffb)

Files changed: 11

```
 .graphify/CHANGES.md                               |  29 ++++
 .omo/plans/arquitectura-graphrag-saas.md           | 116 +++++++++++++---
 architecture/contract.yaml                         | 112 +++++++++++++++
 docs/adr/0001-multi-tenancy-por-organizacion.md    |  21 +++
 docs/adr/0002-pagos-manuales-con-comprobante.md    |  30 ++++
 docs/adr/0003-proveedor-central-de-ia.md           |  22 +++
 docs/adr/0004-separacion-postgresql-neo4j.md       |  24 ++++
 .../0005-enforcement-arquitectonico-estricto.md    |  29 ++++
 docs/adr/0006-retencion-de-datos-30-dias.md        |  23 ++++
 docs/adr/0007-canales-web-y-telegram.md            |  22 +++
 .../0008-modelos-openrouter-openai-embeddings.md   |  24 ++++
 docs/architecture.md                               | 152 +++++++++++++++++++++
 12 files changed, 586 insertions(+), 18 deletions(-)
```

## 6719a2797b5107c51d5fcb8ecc0dda34d9a8fea1 — 2026-08-15T20:29:11Z

**feat: commit product implementation (backend + frontend + infra)**

Project implementation that was sitting on disk untracked:
- backend/: FastAPI app structure with all 6 architecture components
  * api/routes/: auth, organizations, invitations, documents, queries, admin
  * core/: config, security
  * db/: session
  * schemas/, services/, workers/, ingestion/ (embedder, langchain_loader,
    text_extractor, entity_extractor), orchestration/langgraph_flow,
    storage/ (postgres, neo4j_graph, s3_store), observability/langsmith,
    bot/telegram
  * tests/: contract, auth_rbac, quotas, sanitize_text, graphrag_phase2,
    phase4_channels
  * Dockerfile, pyproject.toml, .env.example

- frontend/: Next.js app with App Router
  * app/dashboard/, app/organizations/[orgId]/chat/, .../documents/
  * lib/api.ts, lib/types.ts, proxy.ts
  * package.json, package-lock.json, configs (next, tsconfig, postcss,
    eslint)
  * AGENTS.md, CLAUDE.md, README.md

- infra: docker-compose.yml, tools/check_contract.py
- config: .graphifyignore, .omo/boulder.json
- opencode: opencode.json update (post-graphify-plugin install)

EXCLUDED for safety (not in commit):
- backend/.env (contains OPENROUTER_API_KEY, gitignored)
- frontend/.env.local (NEXT_PUBLIC_API_URL, gitignored)
- backend/data/documents/ (tenant user data)
- backend/tmp/ (working files)
- backend/.venv/, frontend/node_modules/, frontend/.next/,
  __pycache__/, .pytest_cache/, .ruff_cache/ (gitignored)

- .graphify/CHANGES.md: carries the entry the post-commit hook wrote
  for the previous commit (2347601)

Files changed: 75

```
 .graphify/CHANGES.md                               |   51 +
 .graphifyignore                                    |   10 +
 .omo/boulder.json                                  |   14 +
 .opencode/opencode.json                            |    1 +
 backend/.env.example                               |   10 +
 backend/Dockerfile                                 |   16 +
 backend/app/api/deps.py                            |   64 +
 backend/app/api/routes/admin.py                    |   85 +
 backend/app/api/routes/auth.py                     |   79 +
 backend/app/api/routes/documents.py                |   89 +
 backend/app/api/routes/invitations.py              |   66 +
 backend/app/api/routes/organizations.py            |  166 +
 backend/app/api/routes/queries.py                  |   54 +
 backend/app/bot/__init__.py                        |    0
 backend/app/bot/telegram.py                        |  131 +
 backend/app/core/config.py                         |   69 +
 backend/app/core/security.py                       |   27 +
 backend/app/db/session.py                          |   23 +
 backend/app/ingestion/__init__.py                  |    0
 backend/app/ingestion/embedder.py                  |   39 +
 backend/app/ingestion/entity_extractor.py          |   30 +
 backend/app/ingestion/langchain_loader.py          |   17 +
 backend/app/ingestion/text_extractor.py            |   49 +
 backend/app/main.py                                |   39 +
 backend/app/models/__init__.py                     |  200 +
 backend/app/observability/__init__.py              |    0
 backend/app/observability/langsmith.py             |   20 +
 backend/app/orchestration/__init__.py              |    0
 backend/app/orchestration/langgraph_flow.py        |  141 +
 backend/app/schemas/auth.py                        |   26 +
 backend/app/services/email.py                      |   66 +
 backend/app/services/quotas.py                     |   71 +
 backend/app/services/telegram_link.py              |   50 +
 backend/app/storage/__init__.py                    |    0
 backend/app/storage/neo4j_graph.py                 |   59 +
 backend/app/storage/postgres.py                    |   61 +
 backend/app/storage/s3_store.py                    |   50 +
 backend/app/workers/__init__.py                    |    0
 backend/app/workers/tasks.py                       |   61 +
 backend/pyproject.toml                             |   67 +
 backend/tests/conftest.py                          |   39 +
 backend/tests/test_auth_rbac.py                    |   80 +
 backend/tests/test_contract.py                     |   28 +
 backend/tests/test_graphrag_phase2.py              |  103 +
 backend/tests/test_phase4_channels.py              |  119 +
 backend/tests/test_quotas.py                       |   95 +
 backend/tests/test_sanitize_text.py                |   25 +
 docker-compose.yml                                 |   68 +
 frontend/.gitignore                                |   41 +
 frontend/AGENTS.md                                 |    9 +
 frontend/CLAUDE.md                                 |    1 +
 frontend/README.md                                 |   36 +
 frontend/app/dashboard/page.tsx                    |  117 +
 frontend/app/favicon.ico                           |  Bin 0 -> 25931 bytes
 frontend/app/globals.css                           |   26 +
 frontend/app/layout.tsx                            |   28 +
 frontend/app/organizations/[orgId]/chat/page.tsx   |    8 +
 frontend/app/organizations/[orgId]/chat/panel.tsx  |  134 +
 .../app/organizations/[orgId]/documents/page.tsx   |    8 +
 .../app/organizations/[orgId]/documents/panel.tsx  |  115 +
 frontend/app/page.tsx                              |   73 +
 frontend/eslint.config.mjs                         |   18 +
 frontend/lib/api.ts                                |  110 +
 frontend/lib/types.ts                              |   46 +
 frontend/next.config.ts                            |    7 +
 frontend/package-lock.json                         | 6895 ++++++++++++++++++++
 frontend/package.json                              |   26 +
 frontend/postcss.config.mjs                        |    7 +
 frontend/proxy.ts                                  |   27 +
 frontend/public/file.svg                           |    1 +
 frontend/public/globe.svg                          |    1 +
 frontend/public/next.svg                           |    1 +
 frontend/public/vercel.svg                         |    1 +
 frontend/public/window.svg                         |    1 +
 frontend/tsconfig.json                             |   34 +
 tools/check_contract.py                            |   62 +
 76 files changed, 10391 insertions(+)
```

## 622de56865da29e4e1a0e0f338149c91bd3da885 — 2026-08-15T21:09:28Z

**feat: permitir eliminar documentos**

Files changed: 5

```
 backend/app/api/routes/documents.py                | 52 +++++++++++++++++++++-
 backend/app/storage/neo4j_graph.py                 | 15 +++++++
 backend/app/storage/postgres.py                    | 11 ++++-
 .../app/organizations/[orgId]/documents/panel.tsx  | 27 ++++++++++-
 frontend/lib/api.ts                                |  7 +++
 5 files changed, 108 insertions(+), 4 deletions(-)
```

## bb1abda4200e28a88b3211f494528250d1bb84b8 — 2026-08-15T21:23:26Z

**vps0001**

Files changed: 1

```
 backend/app/orchestration/langgraph_flow.py | 36 +++++++++++++++++++++--------
 1 file changed, 27 insertions(+), 9 deletions(-)
```

## 2d9f37672702c11187d9f9bc59d9f5a4dacff1bd — 2026-08-15T21:27:21Z

**vps0001: integrar cambios restantes**

Files changed: 2

```
 .graphify/CHANGES.md              | 147 ++++++++++++++++++++++++++++++++++++++
 backend/app/ingestion/embedder.py |   4 +-
 backend/app/workers/tasks.py      | 141 +++++++++++++++++++++++++++---------
 3 files changed, 257 insertions(+), 35 deletions(-)
```

## be499fbdf8876f504f515f9182a7a9c6b5937a26 — 2026-08-15T21:27:39Z

**vps0001: actualizar bitacora graphify**

Files changed: 0
0

```
 .graphify/CHANGES.md | 13 +++++++++++++
 1 file changed, 13 insertions(+)
```

