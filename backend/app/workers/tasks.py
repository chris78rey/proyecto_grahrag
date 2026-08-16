"""Workers Celery: indexación asíncrona de documentos (componente ingestion-workers.celery-redis).

Pipeline: extraer texto → fragmentar (LangChain) → embed (OpenRouter) → pgvector → grafo Neo4j.
Cada etapa se mide con time.perf_counter; un fallo deja Document.status en "failed".
"""
import logging
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

from celery import Celery

from app.core.config import get_settings
from app.ingestion.embedder import Embedder
from app.ingestion.entity_extractor import (
    SemanticAuthenticationError,
    SemanticExtraction,
    create_semantic_client,
    extract_entities,
    extract_semantic_graph_batch,
)
from app.ingestion.langchain_loader import Chunker
from app.ingestion.text_extractor import extract_pages
from app.storage.postgres import delete_document_chunks, upsert_chunks
from app.storage.s3_store import S3Store

logger = logging.getLogger(__name__)
settings = get_settings()

celery_app = Celery("grahrag", broker=settings.redis_url, backend=settings.redis_url)
celery_app.conf.task_routes = {"app.workers.tasks.*": {"queue": "ingestion"}}

STAGE_TIMEOUT_S = 30.0
SEMANTIC_BATCH_SIZE = 8
SEMANTIC_MAX_CONCURRENCY = 3
PROCESSING_STATUSES = frozenset({"extracting", "vector_processing", "vector_ready", "graph_processing"})


class _Stopwatch:
    def __init__(self) -> None:
        self._t0 = time.perf_counter()

    def elapsed(self) -> float:
        return time.perf_counter() - self._t0


def _update_document_observability(
    document_id: int,
    *,
    status: str | None = None,
    stage: str | None = None,
    timings: dict[str, float] | None = None,
    error: Exception | None = None,
) -> None:
    from app.db.session import SessionLocal
    from app.models import Document

    with SessionLocal() as db:
        doc = db.get(Document, document_id)
        if doc is not None:
            if status is not None:
                doc.status = status
            if stage is not None:
                doc.processing_stage = stage
            if timings is not None:
                doc.timings = dict(timings)
            if error is not None:
                doc.error_type = type(error).__name__
                doc.error_message = str(error)[:2000]
            db.commit()


def _batched[T](items: list[T], size: int) -> list[list[T]]:
    return [items[start:start + size] for start in range(0, len(items), size)]


def _extract_semantic_batches(
    texts: list[str], *, client: object | None, batch_size: int = SEMANTIC_BATCH_SIZE,
    max_concurrency: int = SEMANTIC_MAX_CONCURRENCY,
) -> tuple[list[SemanticExtraction], bool]:
    """Procesa lotes ordenados y corta el documento ante el primer 401.

    El primer lote se ejecuta solo para validar la credencial; los restantes se
    limitan a tres solicitudes simultáneas. El booleano activa fallback total.
    """
    batches = _batched(texts, batch_size)
    results = [SemanticExtraction() for _ in texts]
    if not batches or client is None:
        return results, False

    def store(batch_index: int, extraction: list[SemanticExtraction]) -> None:
        offset = batch_index * batch_size
        results[offset:offset + len(extraction)] = extraction

    try:
        store(0, extract_semantic_graph_batch(batches[0], client=client))
    except SemanticAuthenticationError:
        logger.warning("OpenRouter devolvió 401; se usa fallback heurístico para el documento completo")
        return results, True

    if len(batches) == 1:
        return results, False

    with ThreadPoolExecutor(max_workers=min(max_concurrency, SEMANTIC_MAX_CONCURRENCY)) as executor:
        futures = {
            executor.submit(extract_semantic_graph_batch, batch, client=client): index
            for index, batch in enumerate(batches[1:], start=1)
        }
        for future in as_completed(futures):
            batch_index = futures[future]
            try:
                store(batch_index, future.result())
            except SemanticAuthenticationError:
                logger.warning("OpenRouter devolvió 401; se usa fallback heurístico para el documento completo")
                for pending in futures:
                    pending.cancel()
                return [SemanticExtraction() for _ in texts], True
    return results, False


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
    current_stage = "preparando"
    _update_document_observability(document_id, status="extracting", stage="preparando")
    try:
        s3 = S3Store()
        current_stage = "descarga"
        _update_document_observability(document_id, status="extracting", stage="descarga")
        tmp = Path("tmp") / f"{document_id}-{filename}"
        tmp.parent.mkdir(parents=True, exist_ok=True)

        stage = _Stopwatch()
        s3.download(storage_key, tmp)
        timings["descarga"] = round(stage.elapsed(), 2)
        if timings["descarga"] > STAGE_TIMEOUT_S:
            raise TimeoutError(f"descarga superó {STAGE_TIMEOUT_S}s")

        stage = _Stopwatch()
        current_stage = "extraccion"
        _update_document_observability(document_id, status="extracting", stage="extraccion")
        pages = extract_pages(tmp)
        timings["extraccion"] = round(stage.elapsed(), 2)
        if timings["extraccion"] > STAGE_TIMEOUT_S:
            raise TimeoutError(f"extracción superó {STAGE_TIMEOUT_S}s")

        chunker = Chunker()
        chunk_meta = {"document_id": document_id, "organization_id": organization_id, "filename": filename}
        stage = _Stopwatch()
        current_stage = "fragmentacion"
        _update_document_observability(document_id, status="extracting", stage="fragmentacion")
        chunks = chunker.chunk_pages(pages, chunk_meta)
        timings["fragmentacion"] = round(stage.elapsed(), 2)
        if timings["fragmentacion"] > STAGE_TIMEOUT_S:
            raise TimeoutError(f"fragmentación superó {STAGE_TIMEOUT_S}s")

        stage = _Stopwatch()
        current_stage = "embeddings"
        _update_document_observability(document_id, status="vector_processing", stage="embeddings")
        embedder = Embedder()
        embeddings = embedder.embed_texts([c.text for c in chunks])
        timings["embeddings"] = round(stage.elapsed(), 2)
        if timings["embeddings"] > STAGE_TIMEOUT_S:
            raise TimeoutError(f"embeddings superó {STAGE_TIMEOUT_S}s")

        from app.db.session import SessionLocal

        with SessionLocal() as db:
            stage = _Stopwatch()
            current_stage = "postgres"
            _update_document_observability(document_id, stage="postgres")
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

            # pgvector ya quedó confirmado: el chat puede recuperar este documento
            # aunque Neo4j continúe construyéndose en segundo plano dentro del worker.
            _update_document_observability(
                document_id, status="vector_ready", stage="vector_ready", timings=timings,
            )

            graph_entities: dict[str, dict[str, object]] = {}
            graph_relations: list[dict[str, object]] = []
            provenance: list[dict[str, object]] = []
            semantic_stage = _Stopwatch()
            current_stage = "extraccion_grafo"
            _update_document_observability(document_id, status="graph_processing", stage="extraccion_grafo")
            semantic_client = create_semantic_client()
            extractions, _semantic_auth_failed = _extract_semantic_batches(
                [chunk.text for chunk in chunks], client=semantic_client,
            )
            for chunk, extraction in zip(chunks, extractions, strict=True):
                if extraction.entities:
                    for entity in extraction.entities:
                        data = entity.model_dump()
                        data["normalized_name"] = entity.name.casefold()
                        graph_entities.setdefault(entity.name.casefold(), data)
                    for relation in extraction.relations:
                        graph_relations.append({
                            **relation.model_dump(),
                            "chunk_index": chunk.metadata["chunk_index"],
                            "page_number": chunk.metadata.get("page_number"),
                        })
                else:
                    fallback_entities = extract_entities(chunk.text)
                    for name in fallback_entities:
                        graph_entities.setdefault(name.casefold(), {
                            "name": name, "normalized_name": name.casefold(), "entity_type": "CONCEPT",
                        })
                    for source, target in zip(fallback_entities, fallback_entities[1:], strict=False):
                        graph_relations.append({
                            "source": source, "target": target, "relation_type": "CO_OCCURS_WITH",
                            "evidence": chunk.text[:1000], "chunk_index": chunk.metadata["chunk_index"],
                            "page_number": chunk.metadata.get("page_number"),
                        })
                provenance.append({
                    "chunk_index": chunk.metadata["chunk_index"],
                    "page_number": chunk.metadata.get("page_number"),
                    "source_text": chunk.text,
                })
            timings["extraccion_grafo"] = round(semantic_stage.elapsed(), 2)

        from app.storage.neo4j_graph import Neo4jStore

        stage = _Stopwatch()
        current_stage = "neo4j"
        _update_document_observability(document_id, status="graph_processing", stage="neo4j")
        graph = Neo4jStore()
        graph.store_document_entities(
            organization_id, document_id, list(graph_entities.values()), graph_relations, provenance,
        )
        graph.close()
        timings["neo4j"] = round(stage.elapsed(), 2)
        timings["total"] = round(total.elapsed(), 2)
        _update_document_observability(
            document_id, status="ready", stage="completado", timings=timings,
        )
        logger.info("ingesta %s: %s", document_id, timings)
        return {"document_id": document_id, "status": "ready", "timings": timings}

    except Exception as exc:
        timings["total"] = round(total.elapsed(), 2)
        _update_document_observability(
            document_id, status="failed", stage=current_stage, timings=timings, error=exc,
        )
        logger.exception(
            "ingesta documento=%s organizacion=%s etapa=%s duracion=%ss error=%s",
            document_id,
            organization_id,
            current_stage,
            timings["total"],
            type(exc).__name__,
        )
        raise
    finally:
        if tmp is not None:
            tmp.unlink(missing_ok=True)
