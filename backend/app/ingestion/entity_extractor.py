"""Extracción de entidades y relaciones para el grafo Neo4j.

La extracción semántica usa OpenRouter con salida JSON estructurada. Si el
proveedor no está disponible, las funciones heurísticas mantienen operativa la
ingesta, pero marcan las relaciones como co-ocurrencias.
"""
import json
import logging
import re
from collections import Counter

from openai import AuthenticationError, OpenAI
from pydantic import BaseModel, ConfigDict, Field

from app.core.config import get_settings

logger = logging.getLogger(__name__)

STOPWORDS = {
    "para", "como", "desde", "hasta", "entre", "sobre", "esta", "este", "estos", "estas",
    "donde", "cuando", "quien", "cual", "tambien", "tiene", "tener", "puede", "debe",
    "porque", "segun", "cada", "otro", "otra", "otros", "otras", "ante", "bajo", "contra",
    "hacia", "mediante", "sin", "por", "con", "del", "las", "los", "una", "uno", "unos",
    "unas", "que", "sus", "son", "ser", "fue", "han", "hay", "más", "menos", "muy",
}


class SemanticEntity(BaseModel):
    model_config = ConfigDict(extra="ignore")

    name: str
    entity_type: str = "CONCEPT"
    description: str | None = None


class SemanticRelation(BaseModel):
    model_config = ConfigDict(extra="ignore")

    source: str
    target: str
    relation_type: str = "RELATED_TO"
    evidence: str | None = None
    confidence: float | None = None


class SemanticExtraction(BaseModel):
    model_config = ConfigDict(extra="ignore")

    entities: list[SemanticEntity] = Field(default_factory=list)
    relations: list[SemanticRelation] = Field(default_factory=list)


class SemanticAuthenticationError(RuntimeError):
    """La clave del proveedor fue rechazada durante la extracción semántica."""


def create_semantic_client() -> OpenAI | None:
    """Crea un cliente reutilizable para toda una tarea de ingesta."""
    settings = get_settings()
    if not settings.openrouter_api_key:
        return None
    return OpenAI(
        base_url="https://openrouter.ai/api/v1",
        api_key=settings.openrouter_api_key,
        timeout=30.0,
        max_retries=1,
    )


def extract_entities(text: str, top_n: int = 15) -> list[str]:
    words = re.findall(r"[A-Za-zÁÉÍÓÚáéíóúÑñ0-9][\wÁÉÍÓÚáéíóúÑñ-]{2,}", text)
    counter = Counter(w.lower() for w in words if w.lower() not in STOPWORDS)
    return [word for word, _ in counter.most_common(top_n)]


def extract_relations(entities: list[str], window: int = 5) -> list[tuple[str, str]]:
    relations: set[tuple[str, str]] = set()
    for i, entity in enumerate(entities):
        for j in range(i + 1, min(i + window + 1, len(entities))):
            relations.add(tuple(sorted((entity, entities[j]))))
    return sorted(relations)


def _normalize_name(value: str) -> str:
    return re.sub(r"\s+", " ", value.strip())[:200]


def _coerce_provider_payload(raw: dict[str, object]) -> dict[str, object]:
    """Adapta nombres comunes usados por proveedores al contrato interno."""
    entities: list[dict[str, object]] = []
    for item in raw.get("entities", []) if isinstance(raw.get("entities", []), list) else []:
        if not isinstance(item, dict):
            continue
        entity = dict(item)
        entity.setdefault("name", entity.get("text") or entity.get("label") or entity.get("entity"))
        entity.setdefault("entity_type", entity.get("type") or entity.get("category") or "CONCEPT")
        entities.append(entity)
    payload = dict(raw)
    payload["entities"] = entities
    return payload


def _normalize_extraction(raw: dict[str, object]) -> SemanticExtraction:
    extraction = SemanticExtraction.model_validate(_coerce_provider_payload(raw))
    entities: list[SemanticEntity] = []
    by_name: dict[str, str] = {}
    for entity in extraction.entities:
        name = _normalize_name(entity.name)
        if len(name) < 2 or name.casefold() in by_name:
            continue
        by_name[name.casefold()] = name
        entity.entity_type = re.sub(r"[^A-Za-z0-9_]", "_", entity.entity_type.upper())[:50] or "CONCEPT"
        entity.name = name
        entities.append(entity)

    relations: list[SemanticRelation] = []
    seen: set[tuple[str, str, str]] = set()
    for relation in extraction.relations:
        source = by_name.get(_normalize_name(relation.source).casefold())
        target = by_name.get(_normalize_name(relation.target).casefold())
        if not source or not target or source.casefold() == target.casefold():
            continue
        relation_type = re.sub(r"[^A-Za-z0-9_]", "_", relation.relation_type.upper())[:50] or "RELATED_TO"
        key = (source.casefold(), target.casefold(), relation_type)
        if key in seen:
            continue
        seen.add(key)
        relation.source, relation.target, relation.relation_type = source, target, relation_type
        relation.evidence = (relation.evidence or "")[:2000] or None
        relations.append(relation)
    return SemanticExtraction(entities=entities, relations=relations)


def _is_authentication_error(exc: Exception) -> bool:
    return isinstance(exc, AuthenticationError) or getattr(exc, "status_code", None) == 401


def _batch_prompt(texts: list[str]) -> str:
    blocks = "\n\n".join(f"FRAGMENTO {index}:\n{text}" for index, text in enumerate(texts))
    return (
        "Extrae entidades y relaciones semánticas SOLO presentes en cada fragmento. "
        "Devuelve JSON con la clave chunks: una lista con un objeto por fragmento, "
        "cada objeto con chunk_index, entities y relations. Cada relación debe incluir "
        "source, target, relation_type, evidence (cita breve literal) y confidence entre 0 y 1. "
        "No inventes datos ni relaciones.\n\n" + blocks
    )


def _normalize_batch_extractions(raw: object, expected: int) -> list[SemanticExtraction]:
    result = [SemanticExtraction() for _ in range(expected)]
    if not isinstance(raw, dict):
        return result

    items = raw.get("chunks") or raw.get("extractions")
    if not isinstance(items, list):
        if expected == 1:
            return [_normalize_extraction(raw)]
        return result

    for position, item in enumerate(items):
        if not isinstance(item, dict):
            continue
        index = item.get("chunk_index", position)
        if isinstance(index, int) and 0 <= index < expected:
            result[index] = _normalize_extraction(item)
    return result


def extract_semantic_graph_batch(
    texts: list[str], *, client: OpenAI | None = None, model: str | None = None
) -> list[SemanticExtraction]:
    """Extrae subgrafos de 5–10 fragmentos con una sola llamada a OpenRouter.

    Los errores del proveedor devuelven extracciones vacías para activar el fallback;
    una autenticación sí se propaga para detener el documento sin repetir el 401.
    """
    settings = get_settings()
    if not texts:
        return []
    if not any(text.strip() for text in texts) or not settings.openrouter_api_key:
        return [SemanticExtraction() for _ in texts]
    client = client or create_semantic_client()
    if client is None:
        return [SemanticExtraction() for _ in texts]
    try:
        response = client.chat.completions.create(
            model=model or settings.openrouter_model,
            messages=[
                {"role": "system", "content": "Eres un extractor de conocimiento. Responde únicamente JSON válido."},
                {"role": "user", "content": _batch_prompt(texts)},
            ],
            temperature=0,
            response_format={"type": "json_object"},
        )
        content = response.choices[0].message.content or "{}"
        return _normalize_batch_extractions(json.loads(content), len(texts))
    except Exception as exc:
        if _is_authentication_error(exc):
            raise SemanticAuthenticationError("OpenRouter rechazó la clave de extracción semántica") from exc
        logger.exception("No se pudo extraer el grafo semántico; se usará fallback heurístico")
        return [SemanticExtraction() for _ in texts]


def extract_semantic_graph(text: str, *, client: OpenAI | None = None, model: str | None = None) -> SemanticExtraction:
    """Compatibilidad para extraer un único subgrafo fundamentado en el texto."""
    return extract_semantic_graph_batch([text], client=client, model=model)[0]
