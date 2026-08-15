# Arquitectura inferida

> **Fuente de verdad curada.** Este documento es la ontología de alto nivel del
> proyecto, mantenida manualmente y referenciada por los agentes antes de
> responder preguntas arquitectónicas. Complementa `graphify-out/GRAPH_REPORT.md`
> (vista estructural automática) con relaciones semánticas y de diseño que el
> grafo auto-generado no captura.
>
> **Mapeo de comunidades:** Las 9 comunidades aquí descritas son macro-clusters
> de dominio; `graphify-out/.graphify_labels.json` contiene 33 micro-clusters
> estructurales. Ambos sistemas coexisten — este archivo es la lectura de
> negocio, el grafo es la lectura de código.

## Estado arquitectónico

El repositorio contiene actualmente la definición del producto, las decisiones arquitectónicas, las reglas operativas de los agentes y la integración de Graphify con OpenCode.

Los componentes FastAPI, Next.js, Celery, Redis, PostgreSQL, pgvector, Neo4j, Telegram y Coolify están definidos como contratos arquitectónicos en `inst.md` y `.omo/drafts/arquitectura-graphrag-saas.md`, pero todavía no poseen implementaciones ejecutables dentro del repositorio.

El archivo `.omo/plans/arquitectura-graphrag-saas.md` representa el plan de implementación derivado de `.omo/drafts/arquitectura-graphrag-saas.md`, aunque sus tareas y criterios de aceptación todavía permanecen como marcadores pendientes.

## Relaciones dinámicas inferidas

- El archivo `.opencode/opencode.json` carga dinámicamente el módulo `.opencode/plugins/graphify.js` mediante la ruta declarada en la propiedad `plugin`.
- La función `GraphifyPlugin` de `.opencode/plugins/graphify.js` registra dinámicamente el callback `tool.execute.before` en el ciclo de ejecución de OpenCode.
- El callback `tool.execute.before` modifica dinámicamente `output.args.command` cuando `input.tool` tiene el valor `bash`.
- La función `GraphifyPlugin` utiliza `join` para resolver la ubicación dinámica de `graphify-out/graph.json` dentro del directorio activo del proyecto.
- La función `GraphifyPlugin` utiliza `existsSync` para habilitar el recordatorio únicamente cuando existe `graphify-out/graph.json`.
- El callback `tool.execute.before` antepone un comando `echo` al comando Bash original y conserva posteriormente la ejecución de `output.args.command`.
- La variable cerrada `reminded` controla el estado interno de `GraphifyPlugin` e impide que el recordatorio sea inyectado más de una vez durante la misma sesión.
- El callback `tool.execute.before` se relaciona dinámicamente con los comandos `graphify query`, `graphify path` y `graphify explain` descritos en `AGENTS.md`, aunque no los ejecuta directamente.
- El flujo de post-commit descrito en `.graphify/CHANGES.md` invoca dinámicamente `graphify reflect` para consolidar los resultados almacenados en `graphify-out/memory/`.
- El flujo de actualización descrito en `AGENTS.md` invoca `graphify update .` después de modificar código para sincronizar `graphify-out/graph.json`.
- La configuración `default_prompt` de `.agents/skills/i-have-adhd/agents/openai.yaml` provoca la carga dinámica de la habilidad `i-have-adhd` cuando un agente compatible la invoca explícitamente.
- El comando personalizado definido en `.agents/skills/i-have-adhd/agents/gemini.toml` aplica dinámicamente las reglas de presentación de `.agents/skills/i-have-adhd/SKILL.md` durante una sesión de Gemini CLI.

## Relaciones semánticamente similares

- El prompt definido en `.agents/skills/i-have-adhd/agents/gemini.toml` es `semantically_similar_to` a las reglas de `.agents/skills/i-have-adhd/SKILL.md` porque ambos exigen respuestas orientadas a la acción, pasos numerados, límites de longitud y ausencia de preámbulos.
- La configuración `.agents/skills/i-have-adhd/agents/openai.yaml` es `semantically_similar_to` a `.agents/skills/i-have-adhd/agents/gemini.toml` porque ambas adaptan la misma habilidad para diferentes entornos de agentes.
- La definición del producto contenida en `inst.md` es `semantically_similar_to` a `.omo/drafts/arquitectura-graphrag-saas.md` porque ambos describen el asistente GraphRAG empresarial, sus canales, su stack tecnológico y su despliegue.
- El componente `api-orquestacion` de `.omo/drafts/arquitectura-graphrag-saas.md` es `semantically_similar_to` al backend FastAPI, LangChain, LangGraph y LangSmith especificado en `inst.md`.
- El componente `conocimiento-datos` de `.omo/drafts/arquitectura-graphrag-saas.md` es `semantically_similar_to` al flujo de PostgreSQL, pgvector y Neo4j descrito en `inst.md`.
- El componente `ingestion-workers` de `.omo/drafts/arquitectura-graphrag-saas.md` es `semantically_similar_to` al procesamiento mediante Celery y Redis definido en `inst.md`.
- Las reglas de Graphify contenidas en `AGENTS.md` son `semantically_similar_to` al recordatorio generado por `GraphifyPlugin` porque ambos promueven consultas focalizadas antes de revisar archivos o reportes completos.
- La sección de memoria y reflexión de `AGENTS.md` es `semantically_similar_to` al flujo documentado en `.graphify/MEMORY-TEMPLATE.md` porque ambos describen `save-result`, los resultados `dead_end`, `corrected` y `useful`, y la posterior consolidación mediante `reflect`.
- La bitácora `.graphify/CHANGES.md` es `semantically_similar_to` al historial consultado mediante `git log` y `git show` porque ambos representan la evolución del repositorio por commit.

## Relaciones conceptuales del producto

- El componente `experiencia-cliente` de `.omo/drafts/arquitectura-graphrag-saas.md` está `conceptually_related_to` con Next.js y el bot de Telegram definidos en `inst.md`.
- La aplicación Next.js está `conceptually_related_to` con FastAPI porque la interfaz web necesita consumir autenticación, documentos, consultas, cuotas y administración mediante la API.
- El bot de Telegram está `conceptually_related_to` con FastAPI porque debe reutilizar la identidad, las consultas GraphRAG, las citas y las cuotas de la aplicación web.
- El bot de Telegram está `conceptually_related_to` con la identidad web porque una cuenta de Telegram debe vincularse previamente con un usuario y una organización existentes.
- El componente `identidad-comercial` está `conceptually_related_to` con PostgreSQL porque usuarios, organizaciones, membresías, planes, pagos, cuotas y vencimientos requieren integridad transaccional.
- Los roles `Propietario`, `Administrador` y `Miembro` definidos en `.omo/drafts/arquitectura-graphrag-saas.md` están `conceptually_related_to` con las políticas de aislamiento por tenant almacenadas en PostgreSQL.
- Los planes `Gratis`, `Intermedio` y `Plus` están `conceptually_related_to` con el contador mensual de consultas porque la diferenciación comercial inicial depende de cuotas por organización.
- La aprobación manual de pagos está `conceptually_related_to` con el vencimiento de la suscripción porque la aprobación establece la fecha hasta la cual una organización mantiene acceso.
- El período de gracia de siete días está `conceptually_related_to` con el modo de solo lectura porque una suscripción vencida conserva sus datos mientras bloquea consultas y cargas nuevas.
- El componente `api-orquestacion` está `conceptually_related_to` con LangGraph porque las consultas requieren un flujo controlado de recuperación, validación, generación y respuesta.
- LangChain está `conceptually_related_to` con la carga, fragmentación, generación de embeddings y recuperación de documentos descritas en `inst.md`.
- LangSmith está `conceptually_related_to` con las pruebas y la observabilidad porque debe registrar trazas, calidad, errores, latencia y consumo de modelos.
- El modelo principal de OpenRouter está `conceptually_related_to` con el modelo de fallback definido en `.omo/drafts/arquitectura-graphrag-saas.md` porque ambos proporcionan continuidad a la generación de respuestas.
- El proveedor de embeddings está `conceptually_related_to` con pgvector porque la dimensión y el modelo utilizados deben permanecer estables durante la vida del índice.
- El componente `ingestion-workers` está `conceptually_related_to` con Celery porque la extracción de texto, fragmentación, embeddings y construcción del grafo son tareas prolongadas y reintentables.
- Celery está `conceptually_related_to` con Redis porque Redis actúa como intermediario de las tareas asíncronas y coordina la entrega de trabajo a los workers.
- Los workers están `conceptually_related_to` con el almacenamiento S3 porque recuperan los archivos originales antes de extraer y procesar su contenido.
- Los workers están `conceptually_related_to` con pgvector porque generan y persisten los embeddings de los fragmentos.
- Los workers están `conceptually_related_to` con Neo4j porque extraen entidades y relaciones y construyen el grafo de conocimiento.
- PostgreSQL y pgvector están `conceptually_related_to` porque los vectores deben conservar referencias al tenant, documento, fragmento, versión y permisos almacenados en el modelo transaccional.
- pgvector está `conceptually_related_to` con Neo4j porque la búsqueda semántica recupera candidatos y el recorrido del grafo amplía las entidades y relaciones relevantes.
- Neo4j está `conceptually_related_to` con el generador de respuestas porque aporta contexto relacional para preguntas que no pueden resolverse únicamente mediante similitud vectorial.
- Las citas están `conceptually_related_to` con los fragmentos recuperados porque cada afirmación verificable debe conservar una referencia al documento y ubicación de origen.
- La advertencia de información insuficiente está `conceptually_related_to` con la validación de evidencias porque el sistema debe abstenerse de responder cuando las fuentes recuperadas no sustentan la conclusión.
- El componente `infraestructura-operacion` está `conceptually_related_to` con Docker Compose porque Next.js, FastAPI, Celery, Redis, PostgreSQL, Neo4j y Telegram se despliegan como contenedores separados.
- Docker Compose está `conceptually_related_to` con Coolify porque Coolify administra la construcción, configuración, red y ciclo de vida de los contenedores en Contabo.
- Los volúmenes persistentes están `conceptually_related_to` con PostgreSQL y Neo4j porque sus datos deben sobrevivir a reconstrucciones y reemplazos de contenedores.
- Las copias externas están `conceptually_related_to` con el RPO de 24 horas y el RTO menor a 8 horas definidos en `.omo/drafts/arquitectura-graphrag-saas.md`.
- La superadministración está `conceptually_related_to` con tenants, planes, pagos, cuotas, modelos y métricas, pero no con la lectura ordinaria de fuentes privadas.
- La matriz requisito–componente–código–prueba–telemetría está `conceptually_related_to` con los gates de CI porque cada componente obligatorio debe demostrar implementación, pruebas y uso real.

## Relaciones conceptuales de Graphify

- `GraphifyPlugin` está `conceptually_related_to` con `graphify-out/graph.json` porque la existencia de ese archivo determina si el plugin inyecta el recordatorio.
- `.gitignore` está `conceptually_related_to` con `graphify-out/` porque declara sus resultados como artefactos regenerables que no deben incorporarse al control de versiones.
- `AGENTS.md` está `conceptually_related_to` con `graphify-out/GRAPH_REPORT.md` porque autoriza su lectura para revisiones arquitectónicas amplias.
- `AGENTS.md` está `conceptually_related_to` con `graphify-out/wiki/index.md` porque lo establece como entrada preferida para navegación general cuando existe.
- `AGENTS.md` está `conceptually_related_to` con `graphify-out/reflections/LESSONS.md` porque exige revisar las lecciones consolidadas antes de iniciar tareas relacionadas.
- `.graphify/MEMORY-TEMPLATE.md` está `conceptually_related_to` con `graphify-out/memory/` porque define el esquema de cada resultado persistido mediante `graphify save-result`.
- `.graphify/CHANGES.md` está `conceptually_related_to` con `graphify update .` porque los cambios confirmados se incorporan nuevamente al corpus del grafo.
- `skills-lock.json` está `conceptually_related_to` con `.agents/skills/i-have-adhd/SKILL.md` porque registra el origen, la ubicación y el hash de la habilidad instalada.
- `.omo/drafts/arquitectura-graphrag-saas.md` está `conceptually_related_to` con `.omo/plans/arquitectura-graphrag-saas.md` porque el borrador aprobado constituye la entrada contractual del plan de trabajo.

## Razones de diseño inferidas

- Razón de diseño (# WHY): `GraphifyPlugin` no ejecuta automáticamente `graphify query` porque su responsabilidad actual es orientar al agente sin sustituir la decisión contextual sobre la consulta necesaria.
- Razón de diseño (# WHY): `GraphifyPlugin` consulta `graphify-out/graph.json` antes de modificar comandos para no recomendar una herramienta cuyo índice todavía no existe.
- Razón de diseño (# WHY): la variable `reminded` evita contaminar cada ejecución Bash con el mismo mensaje y mantiene legible la salida de herramientas.
- Razón de diseño (# WHY): `graphify-out/` está excluido en `.gitignore` porque representa un índice regenerable, mientras `.graphify/CHANGES.md` conserva la evolución verificable basada en commits.
- Razón de diseño (# WHY): `AGENTS.md` declara a Git como fuente de verdad porque el grafo puede estar desactualizado o contener inferencias que no corresponden al estado efectivo del código.
- Razón de diseño (# WHY): `.graphify/MEMORY-TEMPLATE.md` exige utilizar `graphify save-result` para mantener un frontmatter consistente e indexable.
- Razón de diseño (# WHY): `.omo/drafts/arquitectura-graphrag-saas.md` separa PostgreSQL/pgvector de Neo4j porque los datos comerciales requieren transacciones y aislamiento, mientras el conocimiento requiere recorridos relacionales.
- Razón de diseño (# WHY): la ingesta se ejecuta mediante Celery y Redis porque la extracción, vectorización y construcción del grafo no deben bloquear las solicitudes HTTP de FastAPI.
- Razón de diseño (# WHY): Telegram se limita a consultas, citas y cuotas porque la carga de documentos y administración multiusuario requieren una interfaz web más controlada.
- Razón de diseño (# WHY): el superadministrador no puede leer fuentes privadas ordinariamente porque la operación comercial no justifica acceso al conocimiento confidencial de cada tenant.
- Razón de diseño (# WHY): el sistema conserva fuentes y datos durante el período de gracia porque una suspensión comercial debe ser reversible sin reconstruir el índice.
- Razón de diseño (# WHY): el modelo de fallback evita que la indisponibilidad de un proveedor detenga completamente el servicio.
- Razón de diseño (# WHY): las respuestas sin evidencia suficiente deben rechazarse de forma transparente porque el valor del producto depende de la verificabilidad de las fuentes.
- Razón de diseño (# WHY): los gates de CI deben bloquear implementaciones incompletas porque declarar una dependencia o desplegar un contenedor no demuestra que el componente participe realmente en el flujo.