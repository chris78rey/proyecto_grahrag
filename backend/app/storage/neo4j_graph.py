"""Acceso a Neo4j: entidades, relaciones y procedencia GraphRAG."""

import re
from collections.abc import Iterator
from typing import Any

from neo4j import GraphDatabase

from app.core.config import get_settings

NEO4J_WRITE_BATCH_SIZE = 250
NEO4J_QUERY_TIMEOUT_S = 60.0


class Neo4jStore:
    def __init__(self) -> None:
        settings = get_settings()
        self._driver = GraphDatabase.driver(
            settings.neo4j_uri,
            auth=(settings.neo4j_user, settings.neo4j_password),
        )

    def close(self) -> None:
        self._driver.close()

    @staticmethod
    def _normalized_name(value: str) -> str:
        return re.sub(r"\s+", " ", value.strip()).casefold()

    @staticmethod
    def _batches(rows: list[dict[str, Any]]) -> Iterator[list[dict[str, Any]]]:
        for start in range(0, len(rows), NEO4J_WRITE_BATCH_SIZE):
            yield rows[start : start + NEO4J_WRITE_BATCH_SIZE]

    def store_document_entities(
        self,
        organization_id: int,
        document_id: int,
        entities: list[dict[str, Any] | str],
        relations: list[dict[str, Any] | tuple[str, str, str]],
        provenance: list[dict[str, Any]] | None = None,
    ) -> None:
        """Guarda el grafo por lotes, preservando evidencia exacta por relación."""
        entity_rows: list[dict[str, Any]] = []
        for entity in entities:
            data = {"name": entity} if isinstance(entity, str) else entity
            name = str(data.get("name") or "").strip()
            if not name:
                continue
            entity_rows.append(
                {
                    "name": name,
                    "normalized_name": self._normalized_name(name),
                    "entity_type": str(data.get("type") or "CONCEPT"),
                }
            )

        relation_rows: list[dict[str, Any]] = []
        for relation in relations:
            if isinstance(relation, tuple):
                source, relation_type, target = relation
                data: dict[str, Any] = {
                    "source": source,
                    "relation_type": relation_type,
                    "target": target,
                }
            else:
                data = relation

            source = str(data.get("source") or "").strip()
            target = str(data.get("target") or "").strip()
            if not source or not target:
                continue
            evidence = str(data.get("evidence") or "").strip()
            chunk_index = data.get("chunk_index")
            page_number = data.get("page_number")
            relation_rows.append(
                {
                    "source_normalized_name": self._normalized_name(source),
                    "target_normalized_name": self._normalized_name(target),
                    "relation_type": str(data.get("relation_type") or "RELATED_TO"),
                    "chunk_index": chunk_index,
                    "page_number": page_number,
                    "evidence": evidence,
                    "confidence": float(data.get("confidence") or 0.0),
                    "evidence_id": f"{document_id}:{chunk_index}:{source}:{target}:{evidence}",
                }
            )

        provenance_rows = [
            {
                "chunk_index": item.get("chunk_index"),
                "page_number": item.get("page_number"),
                "source_text": str(item.get("source_text") or ""),
            }
            for item in (provenance or [])
            if item.get("chunk_index") is not None
        ]

        document_params = {"org_id": organization_id, "doc_id": document_id}
        with self._driver.session() as session:
            session.run(
                "MERGE (org:Organization {id: $org_id}) "
                "MERGE (doc:Document {id: $doc_id, organization_id: $org_id}) "
                "MERGE (org)-[:OWNS]->(doc)",
                **document_params,
                timeout=NEO4J_QUERY_TIMEOUT_S,
            ).consume()

            for batch in self._batches(provenance_rows):
                session.run(
                    "MATCH (doc:Document {id: $doc_id, organization_id: $org_id}) "
                    "UNWIND $rows AS row "
                    "MERGE (chunk:Chunk {document_id: $doc_id, chunk_index: row.chunk_index}) "
                    "SET chunk.organization_id = $org_id, "
                    "chunk.page_number = row.page_number, "
                    "chunk.source_text = row.source_text "
                    "MERGE (doc)-[:HAS_CHUNK]->(chunk)",
                    **document_params,
                    rows=batch,
                    timeout=NEO4J_QUERY_TIMEOUT_S,
                ).consume()

            for batch in self._batches(entity_rows):
                session.run(
                    "MATCH (doc:Document {id: $doc_id, organization_id: $org_id}) "
                    "UNWIND $rows AS row "
                    "MERGE (entity:Entity {organization_id: $org_id, normalized_name: row.normalized_name}) "
                    "SET entity.name = row.name, entity.type = row.entity_type "
                    "MERGE (doc)-[:MENTIONS]->(entity)",
                    **document_params,
                    rows=batch,
                    timeout=NEO4J_QUERY_TIMEOUT_S,
                ).consume()

            for batch in self._batches(relation_rows):
                session.run(
                    "UNWIND $rows AS row "
                    "MATCH (source:Entity {organization_id: $org_id, normalized_name: row.source_normalized_name}) "
                    "MATCH (target:Entity {organization_id: $org_id, normalized_name: row.target_normalized_name}) "
                    "MERGE (source)-[relation:RELATES_TO {organization_id: $org_id, "
                    "document_id: $doc_id, evidence_id: row.evidence_id}]->(target) "
                    "SET relation.relation_type = row.relation_type, "
                    "relation.chunk_index = row.chunk_index, "
                    "relation.page_number = row.page_number, "
                    "relation.source_text = row.evidence, "
                    "relation.confidence = row.confidence",
                    **document_params,
                    rows=batch,
                    timeout=NEO4J_QUERY_TIMEOUT_S,
                ).consume()

    def expand_context(self, organization_id: int, terms: list[str], limit: int = 20) -> list[str]:
        normalized_terms = [self._normalized_name(term) for term in terms if term.strip()]
        if not normalized_terms:
            return []
        with self._driver.session() as session:
            records = session.run(
                "MATCH (entity:Entity {organization_id: $org_id}) "
                "WHERE entity.normalized_name IN $terms "
                "MATCH (entity)-[relation:RELATES_TO {organization_id: $org_id}]-"
                "(neighbor:Entity {organization_id: $org_id}) "
                "RETURN entity.name AS source, relation.relation_type AS relation, neighbor.name AS target "
                "LIMIT $limit",
                org_id=organization_id,
                terms=normalized_terms,
                limit=limit,
            )
            return [f"{record['source']} —{record['relation']}→ {record['target']}" for record in records]

    def expand_context_evidence(
        self,
        organization_id: int,
        terms: list[str],
        limit: int = 12,
    ) -> list[dict[str, Any]]:
        normalized_terms = [self._normalized_name(term) for term in terms if term.strip()]
        if not normalized_terms:
            return []
        with self._driver.session() as session:
            records = session.run(
                "MATCH (entity:Entity {organization_id: $org_id}) "
                "WHERE entity.normalized_name IN $terms "
                "MATCH (entity)-[relation:RELATES_TO {organization_id: $org_id}]-"
                "(neighbor:Entity {organization_id: $org_id}) "
                "RETURN entity.name AS source, relation.relation_type AS relation, neighbor.name AS target, "
                "relation.document_id AS document_id, relation.chunk_index AS chunk_index, "
                "relation.page_number AS page_number, relation.source_text AS source_text, "
                "relation.confidence AS confidence "
                "LIMIT $limit",
                org_id=organization_id,
                terms=normalized_terms,
                limit=limit,
            )
            return [dict(record) for record in records]

    def delete_document(self, document_id: int, organization_id: int | None = None) -> None:
        org_filter = " AND doc.organization_id = $org_id" if organization_id is not None else ""
        params: dict[str, Any] = {"doc_id": document_id}
        if organization_id is not None:
            params["org_id"] = organization_id
        with self._driver.session() as session:
            session.run(
                f"MATCH (doc:Document {{id: $doc_id}}{org_filter}) "
                "OPTIONAL MATCH (doc)-[:HAS_CHUNK]->(chunk:Chunk) "
                "DETACH DELETE doc, chunk",
                **params,
            ).consume()
            session.run(
                "MATCH ()-[relation:RELATES_TO {document_id: $doc_id}]-() "
                "DELETE relation",
                doc_id=document_id,
            ).consume()

    def graph_traversals_total(self, organization_id: int) -> int:
        with self._driver.session() as session:
            record = session.run(
                "MATCH (:Entity {organization_id: $org_id})-"
                "[relation:RELATES_TO {organization_id: $org_id}]-"
                "(:Entity {organization_id: $org_id}) "
                "RETURN count(relation) AS total",
                org_id=organization_id,
            ).single()
            return int(record["total"] if record else 0)
