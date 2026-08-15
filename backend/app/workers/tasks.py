"""Workers Celery: indexación asíncrona de documentos (componente ingestion-workers.celery-redis).

Pipeline: extraer texto → fragmentar (LangChain) → embed (OpenAI) → pgvector → grafo Neo4j.
"""
from pathlib import Path

from celery import Celery

from app.core.config import get_settings
from app.ingestion.embedder import Embedder
from app.ingestion.entity_extractor import extract_entities, extract_relations
from app.ingestion.langchain_loader import Chunker
from app.ingestion.text_extractor import extract_text
from app.storage.postgres import delete_document_chunks, upsert_chunks
from app.storage.s3_store import S3Store

settings = get_settings()

celery_app = Celery("grahrag", broker=settings.redis_url, backend=settings.redis_url)
celery_app.conf.task_routes = {"app.workers.tasks.*": {"queue": "ingestion"}}


@celery_app.task(name="app.workers.tasks.index_document")
def index_document(document_id: int, organization_id: int, storage_key: str, filename: str) -> dict[str, object]:
    """Descarga el original, extrae texto, fragmenta, embebe y guarda en pgvector + Neo4j."""
    s3 = S3Store()
    tmp = Path("tmp") / f"{document_id}-{filename}"
    tmp.parent.mkdir(parents=True, exist_ok=True)
    s3.download(storage_key, tmp)

    text = extract_text(tmp)
    chunker = Chunker()
    chunk_meta = {"document_id": document_id, "organization_id": organization_id, "filename": filename}
    chunks = chunker.chunk_text(text, chunk_meta)

    embedder = Embedder()
    embeddings = embedder.embed_texts([c.text for c in chunks])

    from app.db.session import SessionLocal

    with SessionLocal() as db:
        delete_document_chunks(db, organization_id, document_id)
        upsert_chunks(
            db,
            organization_id,
            document_id,
            [{"content": c.text, "metadata": c.metadata, "embedding": emb}
             for c, emb in zip(chunks, embeddings, strict=True)],
        )

        entities = extract_entities(text)
        relations = extract_relations(entities)

    from app.storage.neo4j_graph import Neo4jStore

    graph = Neo4jStore()
    graph.store_document_entities(organization_id, document_id, entities, relations)
    graph.close()

    tmp.unlink(missing_ok=True)
    return {"document_id": document_id, "status": "ready", "chunks": len(chunks), "entities": len(entities)}
