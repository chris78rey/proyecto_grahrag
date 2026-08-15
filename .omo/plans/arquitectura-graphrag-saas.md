# arquitectura-graphrag-saas - Work Plan

## TL;DR (For humans)
<!-- Fill this LAST, after the detailed plan below is written, so it summarizes the REAL plan. -->
<!-- Plain English for a non-engineer: NO file paths, NO todo numbers, NO wave/agent/tool names. -->

**What you'll get:** la arquitectura completa de tu SaaS GraphRAG escrita en documentos canÃ³nicos (mapa C4, 8 decisiones formales y un contrato verificable) y el grafo Graphify reconstruido en modo profundo, de modo que cualquier agente o desarrollador pueda consultarla y ningÃºn componente pueda "olvidarse" en la implementaciÃ³n.

**Why this approach:** la arquitectura deja de ser solo texto y se convierte en contrato con enforcement estricto (ADR-0005): cada componente obligatorio queda ligado a cÃ³digo, prueba y mÃ©trica futura, y Graphify pasa a ser la memoria consultable del proyecto.

**What it will NOT do:** no escribe cÃ³digo de producto, no crea pipelines de CI reales todavÃ­a (el contrato queda listo para esa fase) y no cambia ninguna decisiÃ³n ya aprobada.

**Effort:** Medium
**Risk:** Low - todo es documentaciÃ³n y regeneraciÃ³n de grafo; sin tocar sistemas en producciÃ³n.
**Decisions to sanity-check:** enforcement estricto en CI (bloquea merges que omitan componentes), cuotas 20/500/1000, retenciÃ³n de 30 dÃ­as.

Your next move: ejecutar el plan con `$start-work`. Full execution detail follows below.

---

> TL;DR (machine): Medium effort, low risk; deliverables = docs/architecture.md + 8 ADRs + architecture/contract.yaml + rebuilt graphify graph + 5 query verifications.

## Scope
### Must have
- `docs/architecture.md`: documento canÃ³nico C4 (contexto + contenedores) con flujos de ingesta y consulta, contratos de API, modelo de seguridad multi-tenant, polÃ­ticas de planes/cuotas, pagos manuales, retenciÃ³n, backups y degradaciÃ³n.
- `docs/adr/`: ADRs numerados (0001â€“0008) para las decisiones con consecuencia: multi-tenancy, pagos manuales, proveedor IA central, separaciÃ³n PostgreSQL/Neo4j, enforcement arquitectÃ³nico, retenciÃ³n de 30 dÃ­as, canales, y modelos OpenRouter+OpenAI.
- `architecture/contract.yaml`: contrato mÃ¡quina-legible que mapea cada componente obligatorio â†’ mÃ³dulo de cÃ³digo esperado â†’ prueba obligatoria â†’ mÃ©trica de producciÃ³n. Es la fuente que los gates de CI leerÃ¡n en la fase de implementaciÃ³n.
- ReconstrucciÃ³n de Graphify con `--mode deep` sobre el corpus actualizado (inst.md + docs/ + architecture/) y regeneraciÃ³n de `graph.json`, `graph.html`, `GRAPH_REPORT.md`.
- VerificaciÃ³n: `graphify query` debe responder sin contradicciones las preguntas de arquitectura crÃ­ticas; el informe de salud del grafo debe salir limpio.
### Must NOT have (guardrails, anti-slop, scope boundaries)
- NO implementar cÃ³digo de producto (backend, frontend, workers, bot, esquemas de base de datos, docker-compose).
- NO crear herramientas de CI reales todavÃ­a: el contrato se entrega como documento mÃ¡quina-legible; su ejecuciÃ³n llega en la fase de implementaciÃ³n.
- NO inventar decisiones no confirmadas en `.omo/drafts/arquitectura-graphrag-saas.md` (el borrador es la Ãºnica fuente de decisiones).
- NO editar `graph.html` o `graph.json` a mano: siempre se regeneran desde el pipeline.
- NO redirigir salida de Python con `>` en PowerShell 5.1 (produce UTF-16 LE y rompe lecturas posteriores); usar scripts `.py` en `C:\Users\crrb\AppData\Local\Temp\opencode\`.

## Verification strategy
> Zero human intervention - all verification is agent-executed.
- Test decision: tests-after. Este plan produce documentos y artefactos de grafo, no lÃ³gica ejecutable; la verificaciÃ³n es por aserciones sobre archivos y consultas a Graphify. El TDD confirmado por el usuario aplica a la FASE SIGUIENTE (implementaciÃ³n del producto) y queda registrado en los ADRs.
- Evidence: `.omo/evidence/task-<N>-arquitectura-graphrag-saas.md` por tarea, conteniendo el comando exacto ejecutado y su salida relevante.

## Execution strategy
### Parallel execution waves
> Target 5-8 todos per wave. Fewer than 3 (except the final) means you under-split.
- Wave 1 (todos 1-2): fuentes canÃ³nicas â€” architecture.md + ADRs. Secuencial entre sÃ­ porque los ADRs referencian secciones del documento principal.
- Wave 2 (todo 3): contrato mÃ¡quina-legible, depende de los nombres de componentes fijados en Wave 1.
- Wave 3 (todos 4-5): re-extracciÃ³n Graphify deep + regeneraciÃ³n de outputs. Secuencial.
- Wave 4 (todo 6): verificaciÃ³n por consultas al grafo.

### Dependency matrix
| Todo | Depends on | Blocks | Can parallelize with |
| --- | --- | --- | --- |
| 1 | â€” | 2,3 | â€” |
| 2 | 1 | 3 | â€” |
| 3 | 1,2 | 4 | â€” |
| 4 | 3 | 5,6 | â€” |
| 5 | 4 | 6 | â€” |
| 6 | 4,5 | â€” | â€” |

## Todos
> Implementation + Test = ONE todo. Never separate.
<!-- APPEND TASK BATCHES BELOW THIS LINE WITH edit/apply_patch - never rewrite the headers above. -->
- [x] 1. Escribir `docs/architecture.md` canÃ³nico
  What to do / Must NOT do: Crear `G:\codex_projects\proyecto_grahrag\docs\architecture.md` en espaÃ±ol, con estas secciones exactas: (a) Resumen ejecutivo; (b) C4 nivel 1 â€” contexto del sistema (actores: Propietario, Administrador de organizaciÃ³n, Miembro, Superadministrador plataforma; sistemas externos: OpenRouter, OpenAI embeddings, Telegram, email/SMTP, S3-compatible, pagos manuales offline); (c) C4 nivel 2 â€” los seis contenedores confirmados: experiencia-cliente (Next.js + bot Telegram), identidad-comercial (FastAPI + PostgreSQL), api-orquestacion (FastAPI + LangGraph), ingestion-workers (Celery + Redis), conocimiento-datos (PostgreSQL+pgvector + Neo4j), infraestructura-operacion (Coolify/Docker Compose en Contabo); (d) flujo de ingesta paso a paso y flujo de consulta paso a paso; (e) contratos de API REST (endpoints de auth, organizaciones, miembros/invitaciones, documentos, consultas, suscripciones/comprobantes, administraciÃ³n; cada endpoint con mÃ©todo, ruta, rol requerido y respuesta); (f) modelo de seguridad: aislamiento por `organization_id`, JWT, roles Propietario/Admin/Miembro, invitaciones por email con expiraciÃ³n, superadmin sin lectura de fuentes salvo consentimiento auditado; (g) planes y cuotas: Gratis 20 / Intermedio 500 / Plus 1000 consultas mensuales por organizaciÃ³n, 1 GB de fuentes comÃºn, ciclo de vida de suscripciÃ³n manual (comprobante â†’ aprobaciÃ³n admin â†’ vencimiento â†’ 7 dÃ­as gracia â†’ solo lectura); (h) polÃ­tica de datos: privacidad por tenant, cifrado en trÃ¡nsito y reposo, retenciÃ³n de conversaciones y auditorÃ­a 30 dÃ­as, fuentes hasta eliminaciÃ³n solicitada, backup diario externo con RPO 24 h y RTO < 8 h; (i) degradaciÃ³n: fallar con transparencia, sin inventar respuestas, reintentos limitados, trazabilidad del incidente; (j) estrategia de pruebas del producto: TDD en permisos/cuotas/pagos/aislamiento/recuperaciÃ³n, tests-after en integraciÃ³n/UI/E2E; (k) glosario. Toda cifra o polÃ­tica DEBE coincidir con las decisiones del borrador. Must NOT: introducir tecnologÃ­as no decididas (p. ej. no nombrar modelo LLM concreto; decir "modelo principal configurable vÃ­a OpenRouter + fallback secundario"), no mezclar espaÃ±ol/inglÃ©s en nombres de secciÃ³n, no dejar placeholders.
  Parallelization: Wave 1 | Blocked by: â€” | Blocks: 2,3
  References (executor has NO interview context - be exhaustive): `.omo/drafts/arquitectura-graphrag-saas.md` (secciÃ³n Decisions completa: lÃ­neas de decisiones 1-15), `inst.md:1-151` (contexto original), `graphify-out/GRAPH_REPORT.md:49-65` (comunidades actuales).
  Acceptance criteria (agent-executable): `Test-Path docs\architecture.md` = True; el archivo contiene las 11 secciones (a-k) como encabezados `##`; `Select-String -Path docs\architecture.md -Pattern "organization_id|multi-tenant|OpenRouter|RPO 24|1000 consultas|7 dÃ­as"` devuelve â‰¥6 coincidencias; ninguna lÃ­nea contiene "TODO", "TBD" o "placeholder".
  QA scenarios (name the exact tool + invocation): happy â€” `Get-Content docs\architecture.md | Select-String "## "` cuenta â‰¥11 secciones. failure â€” `Select-String -Pattern "Stripe|GPT-4|gpt-4|webhook de pago"` debe devolver 0 coincidencias (pagos son manuales, modelo no fijado). Evidence `.omo/evidence/task-1-arquitectura-graphrag-saas.md`
  Commit: Y | docs(architecture): add canonical C4 architecture document

- [x] 2. Escribir ADRs 0001â€“0008
  What to do / Must NOT do: Crear `G:\codex_projects\proyecto_grahrag\docs\adr\` con ocho archivos `0001-multi-tenancy-por-organizacion.md`, `0002-pagos-manuales-con-comprobante.md`, `0003-proveedor-central-de-ia.md`, `0004-separacion-postgresql-neo4j.md`, `0005-enforcement-arquitectonico-estricto.md`, `0006-retencion-de-datos-30-dias.md`, `0007-canales-web-y-telegram.md`, `0008-modelos-openrouter-openai-embeddings.md`. Formato por ADR: `## Estado: Aceptado`, `## Contexto`, `## DecisiÃ³n`, `## Consecuencias` (positivas y negativas), `## Alternativas consideradas`. ADR-0005 debe definir: contrato mÃ¡quina-legible en `architecture/contract.yaml`, regla "componente obligatorio sin cÃ³digo+prueba+telemetrÃ­a = bloqueo de CI", proceso de excepciÃ³n vÃ­a ADR nuevo antes de tocar cÃ³digo, y la cadena requisitoâ†’componenteâ†’mÃ³duloâ†’pruebaâ†’mÃ©trica. ADR-0002 debe fijar el ciclo: cliente carga comprobante â†’ superadmin aprueba/rechaza con referencia â†’ acceso hasta fecha de vencimiento â†’ 7 dÃ­as de gracia â†’ modo solo lectura (sin consultas ni cargas, datos conservados). Must NOT: contradecir ninguna decisiÃ³n del borrador; no marcar ningÃºn ADR como "Propuesto" (todos Aceptados).
  Parallelization: Wave 1 | Blocked by: 1 | Blocks: 3
  References: `.omo/drafts/arquitectura-graphrag-saas.md` (Decisions), `docs/architecture.md` (todo 1, secciones g/h/k para coherencia).
  Acceptance criteria (agent-executable): `Get-ChildItem docs\adr\*.md | Measure-Object` = 8; cada archivo contiene `## Estado: Aceptado` y las 5 secciones; `Select-String -Path docs\adr\0005* -Pattern "contract.yaml|CI|ADR"` â‰¥3 coincidencias.
  QA scenarios: happy â€” script PowerShell que valida las 5 secciones en los 8 archivos y reporta OK. failure â€” `Select-String -Path docs\adr\* -Pattern "Stripe|PayPal|BYOK|ilimitado"` debe devolver 0 (rechazados en entrevista). Evidence `.omo/evidence/task-2-arquitectura-graphrag-saas.md`
  Commit: Y | docs(adr): record architecture decisions 0001-0008

- [x] 3. Escribir `architecture/contract.yaml` (contrato verificable)
  What to do / Must NOT do: Crear `G:\codex_projects\proyecto_grahrag\architecture\contract.yaml` con esta forma por componente (YAML vÃ¡lido, comentarios en espaÃ±ol):
  ```yaml
  version: 1
  enforcement: strict   # ADR-0005: omitir un componente obligatorio bloquea CI
  components:
    - id: conocimiento-datos.neo4j
      obligatorio: true
      proposito: Ampliar contexto de consulta recorriendo entidades y relaciones
      modulo_esperado: backend/retrieval/graph.py        # se crearÃ¡ en fase de implementaciÃ³n
      prueba_obligatoria: tests/integration/test_neo4j_expansion.py
      metrica_produccion: graphrag_neo4j_traversals_total
      flujos: [consulta]
      excepcion: null    # solo vÃ­a ADR nuevo
  ```
  Incluir exactamente 10 componentes: web-nextjs, bot-telegram, api-fastapi, langgraph-orquestacion, langchain-ingesta, celery-redis-workers, postgres-pgvector, neo4j, langsmith, s3-documentos. Cada uno con los 7 campos del ejemplo. AÃ±adir secciÃ³n `gates:` con tres reglas: (1) todo componente `obligatorio: true` debe existir en el Ã¡rbol de cÃ³digo antes de merge; (2) toda `prueba_obligatoria` debe pasar en CI; (3) en despliegue, cada `metrica_produccion` debe emitir al menos un evento en el smoke test post-deploy. Must NOT: crear aÃºn los directorios backend/ o tests/ (fase de implementaciÃ³n); no usar TOML/JSON (YAML por legibilidad humana).
  Parallelization: Wave 2 | Blocked by: 1,2 | Blocks: 4
  References: `docs/adr/0005-enforcement-arquitectonico-estricto.md` (todo 2), `docs/architecture.md` secciones c/d (todo 1), `.omo/drafts/arquitectura-graphrag-saas.md` (Components ledger, 6 componentes â†’ 10 subcomponentes del contrato).
  Acceptance criteria (agent-executable): Python del intÃ©rprete guardado en `graphify-out/.graphify_python` ejecuta `yaml.safe_load` sobre el archivo sin error y confirma: 10 componentes, todos con los 7 campos, `enforcement == "strict"`, `len(gates) == 3`.
  QA scenarios: happy â€” script `C:\Users\crrb\AppData\Local\Temp\opencode\validate_contract.py` imprime `contract OK: 10 components, 3 gates`. failure â€” mismo script debe fallar con cÃ³digo de salida 1 si se borra un campo (verificar borrando temporalmente `metrica_produccion` de un componente en una copia en temp). Evidence `.omo/evidence/task-3-arquitectura-graphrag-saas.md`
  Commit: Y | chore(architecture): add machine-readable architecture contract

- [x] 4. Re-extraer Graphify con --mode deep sobre el corpus ampliado
  What to do / Must NOT do: Desde `G:\codex_projects\proyecto_grahrag`, con el intÃ©rprete de `graphify-out/.graphify_python`: ejecutar `detect` (script Python en temp, no redirecciÃ³n), AST skip (sin cÃ³digo nuevo relevante), extracciÃ³n semÃ¡ntica con subagentes `general` para `inst.md`, `docs/architecture.md`, los 8 ADRs y `architecture/contract.yaml` (chunk size 20-25 â†’ UN solo chunk de 11 archivos, UN solo subagente con el prompt de `references/extraction-spec.md`, CHUNK_PATH absoluto `G:\codex_projects\proyecto_grahrag\graphify-out\.graphify_chunk_01.json`, DEEP_MODE=true), merge Part C, y build con `directed=False`. Must NOT: usar `>` en PowerShell para JSON intermedios (escribir con `Path.write_text` dentro de scripts .py); no pasar `--force` salvo que el shrink-guard (#479) bloquee la escritura y la causa sea legÃ­tima (el grafo crecerÃ¡, no deberÃ­a dispararse); no usar subagente `explore` (read-only, perderÃ­a el chunk).
  Parallelization: Wave 3 | Blocked by: 3 | Blocks: 5,6
  References: `C:\Users\crrb\.claude\skills\graphify\SKILL.md:170-407` (Steps 3-4), `C:\Users\crrb\.claude\skills\graphify\references\extraction-spec.md:1-70`, lecciÃ³n aprendida de esta sesiÃ³n: BOM UTF-16 por redirecciÃ³n PowerShell (usar scripts .py siempre).
  Acceptance criteria (agent-executable): `graphify-out/.graphify_extract.json` contiene â‰¥45 nodos (25 anteriores + â‰¥20 nuevos de la arquitectura); el subagente escribiÃ³ `.graphify_chunk_01.json` con nodos cuyo `source_file` incluye `docs\architecture.md` y `architecture\contract.yaml`.
  QA scenarios: happy â€” conteo de nodos por `source_file` muestra los 5 orÃ­genes nuevos. failure â€” si `graph.html`/JSON intermedios quedan en UTF-16 (`Format-Hex` primer byte = FF FE), repetir escritura con `Path.write_text`. Evidence `.omo/evidence/task-4-arquitectura-graphrag-saas.md`
  Commit: N (artefactos regenerados en todo 5)

- [x] 5. Construir grafo, verificar salud, etiquetar comunidades y regenerar outputs
  What to do / Must NOT do: Ejecutar build+cluster+analyze (Step 4 del skill, `directed=False`), health check (Step 4.5, `diagnose_extraction`), etiquetar las comunidades nuevas con nombres de dominio en espaÃ±ol (2-5 palabras, p. ej. "Modelo Comercial y Planes", "Pipeline GraphRAG", "Infraestructura Contabo", "Gobernanza ArquitectÃ³nica" â€” leer los nodos de cada comunidad antes de nombrar), regenerar `GRAPH_REPORT.md`, `.graphify_labels.json`, `graph.json` y `graph.html` (`graphify export html`). Health check DEBE imprimir "Graph health: OK"; si hay WARNING, corregir la extracciÃ³n antes de seguir (nunca ocultarlo). Must NOT: editar `graph.json`/`graph.html` manualmente; no superar 5 000 nodos sin avisar (no aplica: se esperan <200).
  Parallelization: Wave 3 | Blocked by: 4 | Blocks: 6
  References: `C:\Users\crrb\.claude\skills\graphify\SKILL.md:409-557` (Steps 4-6).
  Acceptance criteria (agent-executable): `graphify-out/graph.json` existe con â‰¥45 nodos y â‰¥60 aristas; salida del health check contiene "Graph health: OK"; `graph.html` regenerado con timestamp posterior al inicio de esta tarea; `.graphify_labels.json` tiene una etiqueta por comunidad.
  QA scenarios: happy â€” `Get-Item graphify-out\graph.html` LastWriteTime reciente + JSON parsea con `ConvertFrom-Json`. failure â€” si `to_json` devuelve False por shrink-guard, detenerse y reportar (el grafo nuevo es mÃ¡s grande; un shrink indica extracciÃ³n perdida). Evidence `.omo/evidence/task-5-arquitectura-graphrag-saas.md`
  Commit: Y | chore(graph): rebuild graphify with architecture corpus (deep mode)

- [x] 6. Verificar la arquitectura consultando el grafo
  What to do / Must NOT do: Ejecutar estas 5 consultas exactas con `graphify query "<...>" --budget 1500` desde `G:\codex_projects\proyecto_grahrag` y guardar cada salida: (1) "Â¿CuÃ¡les son los seis componentes principales del sistema y sus responsabilidades?"; (2) "Â¿CÃ³mo funciona el ciclo de suscripciÃ³n manual desde el comprobante hasta el modo solo lectura?"; (3) "Â¿QuÃ© componentes participan en el flujo de consulta GraphRAG y en quÃ© orden?"; (4) "Â¿QuÃ© decide el ADR de enforcement arquitectÃ³nico y quÃ© gates aplica?"; (5) "Â¿CuÃ¡les son los lÃ­mites de cada plan y la polÃ­tica de retenciÃ³n de datos?". Para cada una, la respuesta del traversal DEBE contener nodos originados en `docs/architecture.md` o `docs/adr/`; si una consulta solo devuelve nodos de `inst.md`, la extracciÃ³n semÃ¡ntica no indexÃ³ el nuevo corpus â†’ repetir todo 4 para ese origen. Ejecutar ademÃ¡s `graphify path "Multi-Tenancy" "Neo4j"` o los dos nodos equivalentes reales del grafo nuevo para confirmar conectividad cruzada. Must NOT: aceptar respuestas vacÃ­as o de un solo nodo como Ã©xito; no modificar el grafo para forzar una respuesta.
  Parallelization: Wave 4 | Blocked by: 4,5 | Blocks: â€”
  References: `C:\Users\crrb\.claude\skills\graphify\SKILL.md:669-678` (query), `graphify-out/GRAPH_REPORT.md` regenerado (todo 5).
  Acceptance criteria (agent-executable): las 5 salidas guardadas en `.omo/evidence/` contienen cada una â‰¥5 nodos y al menos 1 nodo con `src=docs/architecture.md` o `src=docs\adr\`; ninguna respuesta contradice las cifras (20/500/1000, 7 dÃ­as, 30 dÃ­as, RPO 24 h).
  QA scenarios: happy â€” las 5 evidencias cumplen el umbral. failure â€” consulta (4) sin nodos de ADR-0005 â†’ re-extraer con chunk dedicado a ADRs y repetir. Evidence `.omo/evidence/task-6-arquitectura-graphrag-saas.md`
  Commit: N

## Final verification wave
> Runs in parallel after ALL todos. ALL must APPROVE. Surface results and wait for the user's explicit okay before declaring complete.
- [ ] F1. Plan compliance audit
- [ ] F2. Code quality review
- [ ] F3. Real manual QA
- [ ] F4. Scope fidelity

## Commit strategy
3 commits en orden: (1) `docs(architecture)` todo 1, (2) `docs(adr)` todo 2, (3) `chore(architecture)` todo 3 + `chore(graph)` todo 5 pueden fusionarse en uno si el usuario prefiere menos ruido; por defecto separados. No commit de evidencias `.omo/evidence/` salvo que el usuario lo pida. Nunca commit sin solicitud explÃ­cita del usuario al finalizar.

## Success criteria
- `docs/architecture.md`, 8 ADRs y `architecture/contract.yaml` existen y son coherentes con las 15 decisiones del borrador.
- `graphify-out/graph.json` y `graph.html` regenerados con el corpus ampliado; health check OK; â‰¥45 nodos.
- Las 5 consultas de verificaciÃ³n responden con nodos de la nueva documentaciÃ³n y sin contradicciones numÃ©ricas.
- Cero lÃ­neas de cÃ³digo de producto creadas (esto es arquitectura + grafo, no implementaciÃ³n).

