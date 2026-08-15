# AGENTS.md — proyecto_grahrag

Convenciones para cualquier agente que opere en este repositorio.

## graphify

This project has a knowledge graph at graphify-out/ with god nodes, community structure, and cross-file relationships.

When the user types `/graphify`, invoke the `skill` tool with `skill: "graphify"` before doing anything else.

Rules:
- For codebase questions, first run `graphify query "<question>"` when graphify-out/graph.json exists. Use `graphify path "<A>" "<B>"` for relationships and `graphify explain "<concept>"` for focused concepts. These return a scoped subgraph, usually much smaller than GRAPH_REPORT.md or raw grep output.
- Dirty graphify-out/ files are expected after hooks or incremental updates; dirty graph files are not a reason to skip graphify. Only skip graphify if the task is about stale or incorrect graph output, or the user explicitly says not to use it.
- If graphify-out/wiki/index.md exists, use it for broad navigation instead of raw source browsing.
- Read graphify-out/GRAPH_REPORT.md only for broad architecture review or when query/path/explain do not surface enough context.
- After modifying code, run `graphify update .` to keep the graph current (AST-only, no API cost).

## git como fuente de verdad para validar cambios

Git es la fuente de verdad para validar cambios — no los timestamps de archivos, no el grafo.

- `git status` — qué archivos están modificados / staged / untracked.
- `git diff` — working tree vs HEAD (cambios sin commitear).
- `git diff --staged` — index vs HEAD (cambios por commitear).
- `git diff HEAD~1..HEAD` — contenido del último commit.
- `git log --oneline -10` — historial reciente.

## Log de cambios (CHANGES.md)

`.graphify/CHANGES.md` mantiene un resumen por commit (SHA, mensaje, stat, lista de archivos). Es parte del corpus de graphify y se re-indexa en cada commit. Úsalo como bitácora persistente de cambios.

- "qué cambió recientemente" → leer `.graphify/CHANGES.md`.
- Para detalles de un commit → `git show <sha>`.
- Para el contexto semántico → `graphify query "cambios recientes en <área>"`.

## Lecciones aprendidas (memory + reflect)

Graphify mantiene un registro persistente de Q&A y resultados para no repetir errores.

### Antes de empezar una tarea

1. Leer `graphify-out/reflections/LESSONS.md` — bitácora consolidada de errores pasados y sus correcciones.
2. Si la tarea toca un área específica, correr `graphify query "lecciones <área> errores"` para extraer entradas relevantes.

### Cuando algo falla o se corrige

Guardar el resultado para que el grafo lo indexe y `reflect` lo agregue a LESSONS.md:

```bash
graphify save-result \
  --question "<qué se preguntó / qué se intentó>" \
  --answer "<qué respondió el agente o qué pasó>" \
  --type query|path_query|explain \
  --outcome dead_end|corrected|useful \
  --correction "<qué era correcto hacer>" \
  --nodes <nodos_citados_separados_por_espacio>
```

- `--outcome dead_end` — el enfoque no llevó a nada.
- `--outcome corrected` — el usuario/me corrigió; `--correction` obligatorio.
- `--outcome useful` — marcar aciertos para reforzar.

### Cuando se acumulan varias entradas

Regenerar el documento consolidado (el post-commit hook ya lo hace si hay cambios en `graphify-out/memory/`):

```bash
graphify reflect \
  --memory-dir graphify-out/memory \
  --out graphify-out/reflections/LESSONS.md \
  --graph graphify-out/graph.json
```

Parámetros útiles:
- `--half-life-days N` — peso de la señal cae a la mitad cada N días (default 30).
- `--min-corroboration N` — mínimo de resultados útiles para preferir un nodo (default 2).

### Estructura en disco

```
graphify-out/
  memory/              <- entradas individuales (1 .md por save-result)
  reflections/
    LESSONS.md         <- doc consolidado, re-indexado en graph.json
```

## Arquitectura curada (alto nivel)

Para preguntas de arquitectura de negocio — no de implementación concreta — leer:

- **`.graphify/COMMUNITIES.json`** — 9 macro-comunidades curadas (Experiencia Web/Telegram, Identidad/Planes/Pagos, API/Orquestación IA, Ingesta Async, Conocimiento Vectorial/Grafo, Infraestructura/Despliegue, Memoria Graphify, Estilo de Agentes, Planificación). Coexisten con las 33 micro-comunidades estructurales de `graphify-out/.graphify_labels.json`; este archivo es la lectura de dominio.
- **`.graphify/ARCHITECTURE.md`** — análisis curado de relaciones dinámicas, semánticas, conceptuales y razones de diseño (`# WHY`). Complementa `graphify-out/GRAPH_REPORT.md` con información que el grafo auto-generado no captura.

Para preguntas tipo "¿cómo se relaciona X con Y a nivel de producto?", leer `ARCHITECTURE.md`. Para "¿qué funciones llaman a X?", usar `graphify path`.
