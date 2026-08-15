"""Workers Celery: indexación asíncrona de documentos (componente ingestion-workers.celery-redis).

Pipeline: extraer texto → fragmentar (LangChain) → embed (OpenRouter) → pgvector → grafo Neo4j.
Cada etapa se mide con time.perf_counter; un fallo deja Document.status en "failed".
"""
import logging
import time
from pathlib import Path

from celery import Celery

from app.core.config import get_settings
from app.ingestion.embedder import Embedder
from app.ingestion.entity_extractor import extract_entities, extract_relations
from app.ingestion.langchain_loader import Chunker
from app.ingestion.text_extractor import extract_text
from app.storage.postgres import delete_document_chunks, upsert_chunks
from app.storage.s3_store import S3Store

logger = logging.getLogger(__name__)
settings = get_settings()

celery_app = Celery("grahrag", broker=settings.redis_url, backend=settings.redis_url)
celery_app.conf.task_routes = {"app.workers.tasks.*": {"queue": "ingestion"}}

STAGE_TIMEOUT_S = 30.0


class _Stopwatch:
    def __init__(self) -> None:
        self._t0 = time.perf_counter()

    def elapsed(self) -> float:
        return time.perf_counter() - self._t0


def _set_document_status(document_id: int, status: str) -> None:
    from app.db.session import SessionLocal
    from app.models import Document

    with SessionLocal() as db:
        doc = db.get(Document, document_id)
        if doc is not None:
            doc.status = status
            db.commit()


@celery_app.task(name="app.workers.tasks.index_document", bind=True, max_retries=1)
def index_document(
    self: object,
    document_id: int,
    organization_id: int,
    storage_key: str,
    filename: str,
) -> dict[str, object]:
    """Descarga el original, extrae texto, fragmenta, embebe y guarda en pgvector + Neo4j."""
    timings: dict[str, float] = {}
    total = _Stopwatch()
    tmp: Path | None = None
    try:
        s3 = S3Store()
        tmp = Path("tmp") / f"{document_id}-{filename}"
        tmp.parent.mkdir(parents=True, exist_ok=True)

        stage = _Stopwatch()
        s3.download(storage_key, tmp)
        timings["descarga"] = round(stage.elapsed(), 2)
        if timings["descarga"] > STAGE_TIMEOUT_S:
            raise TimeoutError(f"descarga superó {STAGE_TIMEOUT_S}s")

        stage = _Stopwatch()
        text = extract_text(tmp)
        timings["extraccion"] = round(stage.elapsed(), 2)
        if timings["extraccion"] > STAGE_TIMEOUT_S:
            raise TimeoutError(f"extracción superó {STAGE_TIMEOUT_S}s")

        chunker = Chunker()
        chunk_meta = {"document_id": document_id, "organization_id": organization_id, "filename": filename}
        stage = _Stopwatch()
        chunks = chunker.chunk_text(text, chunk_meta)
        timings["fragmentacion"] = round(stage.elapsed(), 2)
        if timings["fragmentacion"] > STAGE_TIMEOUT_S:
            raise TimeoutError(f"fragmentación superó {STAGE_TIMEOUT_S}s")

        stage = _Stopwatch()
        embedder = Embedder()
        embeddings = embedder.embed_texts([c.text for c in chunks])
        timings["embeddings"] = round(stage.elapsed(), 2)
        if timings["embeddings"] > STAGE_TIMEOUT_S:
            raise TimeoutError(f"embeddings superó {STAGE_TIMEOUT_S}s")

        from app.db.session import SessionLocal

        with SessionLocal() as db:
            stage = _Stopwatch()
            delete_document_chunks(db, organization_id, document_id)
            upsert_chunks(
                db,
                organization_id,
                document_id,
                [{"content": c.text, "metadata": c.metadata, "embedding": emb}
                 for c, emb in zip(chunks, embeddings, strict=True)],
            )
            timings["postgres"] = round(stage.elapsed(), 2)
            if timings["postgres"] > STAGE_TIMEOUT_S:
                raise TimeoutError(f"postgres superó {STAGE_TIMEOUT_S}s")

            entities = extract_entities(text)
            relations = extract_relations(entities)

        from app.storage.neo4j_graph import Neo4jStore

        stage = _Stopwatch()
        graph = Neo4jStore()
        graph.store_document_entities(organization_id, document_id, entities, relations)
        graph.close()
        timings["neo4j"] = round(stage.elapsed(), 2)
        if timings["neo4j"] > STAGE_TIMEOUT_S:
            raise TimeoutError(f"neo4j superó {STAGE_TIMEOUT_S}s")

        _set_document_status(document_id, "ready")

        timings["total"] = round(total.elapsed(), 2)
        logger.info("ingesta %s: %s", document_id, timings)
        return {"document_id": document_id, "status": "ready", "timings": timings}

    except Exception as exc:
        _set_document_status(document_id, "failed")
        timings["total"] = round(total.elapsed(), 2)
        logger.exception("ingesta %s falló en %ss: %s", document_id, timings["total"], exc)
        raise
    finally:
        if tmp is not None:
            tmp.unlink(missing_ok=True)
