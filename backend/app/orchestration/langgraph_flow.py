"""Orquestación del flujo de consulta GraphRAG con LangGraph (componente api-orquestacion.langgraph).

Pipeline: retrieve (pgvector) → expand (Neo4j) → validate → generate (OpenRouter con citas).
"""
from typing import TypedDict

from langgraph.graph import END, START, StateGraph
from openai import APIConnectionError, APIStatusError, AuthenticationError, OpenAI

from app.core.config import get_settings


class RAGState(TypedDict, total=False):
    question: str
    organization_id: int
    chunks: list[dict[str, object]]
    entities: list[str]
    graph_evidence: list[dict[str, object]]
    answer: str
    citations: list[str]
    warning: str | None


def _evidence_entity_names(evidence: list[dict[str, object]]) -> list[str]:
    """Extrae nombres de entidades de la evidencia devuelta por Neo4j."""
    names: list[str] = []
    seen: set[str] = set()
    for item in evidence:
        for key in ("source", "target", "name"):
            value = str(item.get(key) or "").strip()
            normalized = value.casefold()
            if value and normalized not in seen:
                names.append(value)
                seen.add(normalized)
    return names


def _retrieve(state: RAGState) -> RAGState:
    """Búsqueda semántica en pgvector: embebe la pregunta y recupera fragmentos del tenant."""
    from app.db.session import SessionLocal
    from app.ingestion.embedder import Embedder
    from app.storage.postgres import semantic_search

    embedder = Embedder()
    query_embedding = embedder.embed_query(state["question"])

    with SessionLocal() as db:
        rows = semantic_search(db, state["organization_id"], query_embedding, limit=5)

    chunks = [
        {"content": r.content, "document_id": r.document_id, "metadata": r.metadata_json}
        for r in rows
    ]
    return {**state, "chunks": chunks}


def _expand(state: RAGState) -> RAGState:
    """Amplía contexto recorriendo entidades relacionadas en Neo4j."""
    if not state.get("chunks"):
        return {**state, "entities": [], "graph_evidence": []}

    from app.ingestion.entity_extractor import extract_entities
    from app.storage.neo4j_graph import Neo4jStore

    terms = extract_entities(state["question"], top_n=5)
    graph = Neo4jStore()
    try:
        evidence = graph.expand_context_evidence(state["organization_id"], terms, limit=10)
    finally:
        graph.close()
    return {
        **state,
        "entities": _evidence_entity_names(evidence),
        "graph_evidence": evidence,
    }


def _validate(state: RAGState) -> RAGState:
    """Si no hay fuentes, activa warning explícito (no inventar respuestas)."""
    if not state.get("chunks"):
        return {**state, "warning": "La fuente no contiene información suficiente para responder con precisión."}
    return state


_SYSTEM_PROMPT = (
    "Eres un asistente que responde SOLO con base en las fuentes proporcionadas. "
    "Cada afirmación debe ir seguida de una cita entre corchetes con el número de fuente, "
    "ejemplo: [1]. Si las fuentes no contienen la respuesta, responde exactamente: "
    "NO_DISPONIBLE y explica qué falta."
)


def _generate(state: RAGState) -> RAGState:
    """Genera la respuesta con citas vía OpenRouter (modelo principal + fallback)."""
    if state.get("warning"):
        return {**state, "answer": "", "citations": []}

    settings = get_settings()
    if settings.openrouter_api_key is None:
        return {
            **state,
            "answer": "",
            "warning": "OPENROUTER_API_KEY no configurada: generación no disponible.",
            "citations": [],
        }

    client = OpenAI(
        base_url="https://openrouter.ai/api/v1",
        api_key=settings.openrouter_api_key,
    )

    context_blocks = [f"[{i + 1}] {c['content']}" for i, c in enumerate(state["chunks"])]
    user_prompt = (
        f"Fuentes:\n{chr(10).join(context_blocks)}\n\n"
        f"Entidades relacionadas: {', '.join(state.get('entities', [])) or 'ninguna'}\n\n"
        f"Evidencia del grafo (con procedencia): {state.get('graph_evidence', [])}\n\n"
        f"Pregunta: {state['question']}"
    )

    try:
        response = client.chat.completions.create(
            model=settings.openrouter_model,
            messages=[
                {"role": "system", "content": _SYSTEM_PROMPT},
                {"role": "user", "content": user_prompt},
            ],
            temperature=0.2,
        )
    except AuthenticationError:
        return {
            **state,
            "answer": "",
            "warning": (
                "La clave de OpenRouter no es válida o expiró. "
                "Actualiza OPENROUTER_API_KEY en backend/.env."
            ),
            "citations": [],
        }
    except (APIConnectionError, APIStatusError):
        return {
            **state,
            "answer": "",
            "warning": "No se pudo contactar al proveedor de IA. Revisa OpenRouter e inténtalo de nuevo.",
            "citations": [],
        }
    content = response.choices[0].message.content or ""
    citations = [str(i + 1) for i in range(len(state["chunks"]))]

    if "NO_DISPONIBLE" in content.upper():
        return {
            **state,
            "answer": content,
            "warning": "La fuente no contiene la respuesta completa.",
            "citations": citations,
        }

    return {**state, "answer": content, "citations": citations}


def build_query_graph() -> object:
    builder = StateGraph(RAGState)
    builder.add_node("retrieve", _retrieve)
    builder.add_node("expand", _expand)
    builder.add_node("validate", _validate)
    builder.add_node("generate", _generate)

    builder.add_edge(START, "retrieve")
    builder.add_edge("retrieve", "expand")
    builder.add_edge("expand", "validate")
    builder.add_edge("validate", "generate")
    builder.add_edge("generate", END)
    return builder.compile()


_QUERY_GRAPH = build_query_graph()


def run_query_flow(question: str, organization_id: int) -> RAGState:
    return _QUERY_GRAPH.invoke({"question": question, "organization_id": organization_id})
