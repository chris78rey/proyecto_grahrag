"""Extracción de entidades y relaciones para el grafo Neo4j.

Fase 2 heurística: extrae términos frecuentes como entidades y co-ocurrencias
como relaciones. La extracción LLM semántica es extensible vía OpenRouter.
"""
import re
from collections import Counter

STOPWORDS = {
    "the", "a", "an", "and", "or", "but", "of", "to", "in", "on", "for",
    "with", "is", "are", "was", "were", "be", "been", "this", "that",
    "de", "la", "el", "los", "las", "un", "una", "y", "o", "e", "del", "al",
    "para", "con", "por", "en", "se", "su", "es", "son", "que", "como",
}


def extract_entities(text: str, top_n: int = 15) -> list[str]:
    words = re.findall(r"[A-Za-zÁÉÍÓÚáéíóúÑñ][A-Za-zÁÉÍÓÚáéíóúÑñ-]{2,}", text)
    counter = Counter(w.lower() for w in words if w.lower() not in STOPWORDS and len(w) > 3)
    return [word for word, _ in counter.most_common(top_n)]


def extract_relations(entities: list[str], window: int = 5) -> list[tuple[str, str]]:
    """Co-ocurrencias de entidades como relaciones (ventana de contexto)."""
    relations: set[tuple[str, str]] = set()
    for i, entity in enumerate(entities):
        for j in range(i + 1, min(i + window + 1, len(entities))):
            pair = (entity, entities[j])
            relations.add(tuple(sorted(pair)))
    return sorted(relations)
