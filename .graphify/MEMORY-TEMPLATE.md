# MEMORY-TEMPLATE.md

Plantilla para entradas en `graphify-out/memory/`. Cada save-result del flujo
de Lecciones Aprendidas produce un archivo `.md` siguiendo este esquema.

> **No edites este archivo a mano para registrar lecciones.** Usa
> `graphify save-result` — eso garantiza el formato correcto y la indexación
> en el grafo.

## Esquema YAML (frontmatter) generado por `save-result`

```yaml
---
question: "<qué se preguntó / qué se intentó>"
answer: "<qué respondió el agente o qué pasó>"
type: query | path_query | explain
outcome: dead_end | corrected | useful
correction: "<qué era correcto hacer>"   # solo si outcome=corrected
nodes:
  - <nodo_citado_1>
  - <nodo_citado_2>
date: 2026-08-15T12:34:56Z
weight: 1.0                              # degradado por half-life en reflect
---
```

## Outcomes — cuándo usar cada uno

| Outcome     | Cuándo aplicarlo                                    | Ejemplo                                   |
|-------------|-----------------------------------------------------|-------------------------------------------|
| `dead_end`  | El enfoque funcionó pero no llevó a nada útil.       | Pregunté al grafo por X; ningún nodo útil. |
| `corrected` | Usuario o yo corregimos el approach.                 | Hice Y; lo correcto era Z.                |
| `useful`    | Acierto confirmado. Refuerza el nodo en futuras Q&A. | Query devolvió la respuesta esperada.     |

## Ejemplo de flujo de trabajo

1. Hago `graphify query "cómo X se conecta con Y"`.
2. La respuesta no ayuda → guardo:
   ```bash
   graphify save-result \
     --question "cómo X se conecta con Y" \
     --answer "el grafo devolvió 3 nodos sin relación clara" \
     --type query \
     --outcome dead_end \
     --nodes "X" "Y"
   ```
3. Sigo iterando hasta que algo funcione o hasta que el usuario corrija.
4. En cada commit, el hook corre `reflect` y consolida las entradas en
   `graphify-out/reflections/LESSONS.md`.
5. Antes de la próxima tarea relacionada, leo LESSONS.md y la query de
   graphify devuelve entradas relevantes con su contexto.

## Anti-patrones

- **NO** guardar entradas sin `--question` y `--answer` legibles.
- **NO** usar `--outcome useful` indiscriminadamente — solo para aciertos reales.
- **NO** omitir `--correction` cuando `--outcome corrected`.
- **NO** editar `.md` de memoria a mano — usar `save-result` para preservar el frontmatter.