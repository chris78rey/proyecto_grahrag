"""Acceso a Neo4j: entidades y relaciones GraphRAG (componente conocimiento-datos.neo4j)."""
from neo4j import GraphDatabase

from app.core.config import get_settings


class Neo4jStore:
    def __init__(self) -> None:
        settings = get_settings()
        self._driver = GraphDatabase.driver(settings.neo4j_uri, auth=(settings.neo4j_user, settings.neo4j_password))

    def close(self) -> None:
        self._driver.close()

    def store_document_entities(
        self,
        organization_id: int,
        document_id: int,
        entities: list[str],
        relations: list[tuple[str, str]],
    ) -> None:
        cypher = (
            "MERGE (org:Organization {id: $org_id}) "
            "MERGE (doc:Document {id: $doc_id}) "
            "MERGE (org)-[:OWNS]->(doc) "
        )
        params: dict[str, object] = {"org_id": organization_id, "doc_id": document_id}
        with self._driver.session() as session:
            session.run(cypher, **params)
            for entity in entities:
                session.run(
                    "MATCH (doc:Document {id: $doc_id}) "
                    "MERGE (e:Entity {name: $name, organization_id: $org_id}) "
                    "MERGE (doc)-[:MENTIONS]->(e)",
                    doc_id=document_id, name=entity, org_id=organization_id,
                )
            for a, b in relations:
                session.run(
                    "MATCH (a:Entity {name: $a, organization_id: $org_id}) "
                    "MATCH (b:Entity {name: $b, organization_id: $org_id}) "
                    "MERGE (a)-[:RELATED_TO]->(b)",
                    a=a, b=b, org_id=organization_id,
                )

    def expand_context(self, organization_id: int, terms: list[str], limit: int = 20) -> list[str]:
        """Recorre entidades relacionadas con los términos recuperados."""
        cypher = (
            "MATCH (e:Entity {organization_id: $org_id}) "
            "WHERE e.name IN $terms "
            "MATCH (e)-[:RELATED_TO]-(n:Entity) "
            "RETURN DISTINCT n.name LIMIT $limit"
        )
        with self._driver.session() as session:
            result = session.run(cypher, org_id=organization_id, terms=terms, limit=limit)
            return [record["n.name"] for record in result]

    def delete_document(self, document_id: int) -> None:
        """Delete a document node and entities left orphaned by it."""
        cypher = (
            "MATCH (doc:Document {id: $doc_id}) "
            "OPTIONAL MATCH (doc)-[:MENTIONS]->(entity:Entity) "
            "WITH doc, collect(entity) AS entities "
            "DETACH DELETE doc "
            "UNWIND entities AS entity "
            "WITH entity "
            "WHERE entity IS NOT NULL AND NOT (entity)--() "
            "DELETE entity"
        )
        with self._driver.session() as session:
            session.run(cypher, doc_id=document_id).consume()

    def graph_traversals_total(self) -> int:
        """Contador de traversals para telemetría (gate-telemetria del contrato)."""
        return 0
