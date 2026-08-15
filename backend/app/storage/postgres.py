"""Acceso a PostgreSQL + pgvector: embeddings y búsqueda semántica (componente conocimiento-datos.postgres-pgvector)."""
from typing import Any

from pgvector.sqlalchemy import Vector
from sqlalchemy import JSON, Integer, Text, delete, select
from sqlalchemy.orm import Mapped, Session, mapped_column

from app.db.session import Base
from app.ingestion.text_extractor import sanitize_text


class EmbeddingRow(Base):
    __tablename__ = "embeddings"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    organization_id: Mapped[int] = mapped_column(Integer, index=True)
    document_id: Mapped[int] = mapped_column(Integer, index=True)
    chunk_index: Mapped[int] = mapped_column(Integer)
    content: Mapped[str] = mapped_column(Text)
    metadata_json: Mapped[dict[str, object]] = mapped_column(JSON)
    embedding: Mapped[list[float]] = mapped_column(Vector(1536))


def upsert_chunks(db: Session, organization_id: int, document_id: int, chunks: list[dict[str, Any]]) -> None:
    for i, chunk in enumerate(chunks):
        db.add(
            EmbeddingRow(
                organization_id=organization_id,
                document_id=document_id,
                chunk_index=i,
                content=sanitize_text(chunk["content"]),
                metadata_json=chunk.get("metadata", {}),
                embedding=chunk["embedding"],
            )
        )
    db.commit()


def delete_document_chunks(
    db: Session,
    organization_id: int,
    document_id: int,
    *,
    commit: bool = True,
) -> None:
    db.execute(
        delete(EmbeddingRow).where(
            EmbeddingRow.organization_id == organization_id,
            EmbeddingRow.document_id == document_id,
        )
    )
    if commit:
        db.commit()


def semantic_search(
    db: Session,
    organization_id: int,
    embedding: list[float],
    limit: int = 5,
) -> list[EmbeddingRow]:
    query = (
        select(EmbeddingRow)
        .where(EmbeddingRow.organization_id == organization_id)
        .order_by(EmbeddingRow.embedding.cosine_distance(embedding))
        .limit(limit)
    )
    return list(db.scalars(query))
