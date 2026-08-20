"""Tests de la Fase 2: extracción de texto, entidades, y flujo LangGraph (con mocks)."""
import json
from pathlib import Path
from threading import Lock
from time import sleep
from types import SimpleNamespace
from unittest.mock import patch

import pytest

from app.ingestion.entity_extractor import (
    SemanticAuthenticationError,
    SemanticExtraction,
    _normalize_extraction,
    extract_entities,
    extract_relations,
    extract_semantic_graph_batch,
)
from app.ingestion.text_extractor import SUPPORTED_EXTENSIONS, UnsupportedFormatError, extract_text


def test_supported_extensions() -> None:
    assert SUPPORTED_EXTENSIONS == {".pdf", ".docx", ".txt", ".md"}


def test_extract_txt(tmp_path: Path) -> None:
    f = tmp_path / "doc.txt"
    f.write_text("contenido de prueba", encoding="utf-8")
    assert extract_text(f) == "contenido de prueba"


def test_extract_unsupported_raises(tmp_path: Path) -> None:
    f = tmp_path / "doc.exe"
    f.write_bytes(b"nope")
    with pytest.raises(UnsupportedFormatError):
        extract_text(f)


def test_extract_entities_filters_stopwords() -> None:
    text = "El administrador configura documentos del sistema y el sistema notifica a administradores"
    entities = extract_entities(text, top_n=5)
    assert "sistema" in entities
    assert "el" not in entities  # stopword


def test_extract_relations_creates_pairs() -> None:
    relations = extract_relations(["a", "b", "c"], window=2)
    assert ("a", "b") in relations
    assert ("a", "c") in relations


def test_normalize_semantic_extraction_preserves_relation_provenance() -> None:
    extraction = _normalize_extraction({
        "entities": [{"name": "  Bodega   Central  "}, {"name": "Medicamento A"}],
        "relations": [{
            "source": "Bodega Central",
            "target": "Medicamento A",
            "relation_type": "ALMACENA",
            "evidence": "La bodega almacena el medicamento.",
            "confidence": 0.9,
        }],
    })
    assert [entity.name for entity in extraction.entities] == ["Bodega Central", "Medicamento A"]
    assert extraction.relations[0].relation_type == "ALMACENA"
    assert extraction.relations[0].evidence == "La bodega almacena el medicamento."


def test_normalize_semantic_extraction_accepts_provider_entity_aliases() -> None:
    extraction = _normalize_extraction({
        "entities": [
            {"id": "e1", "type": "Article", "text": "Art. 49"},
            {"label": "SERCOP", "category": "Organization"},
        ],
        "relations": [],
    })
    assert [entity.name for entity in extraction.entities] == ["Art. 49", "SERCOP"]
    assert [entity.entity_type for entity in extraction.entities] == ["ARTICLE", "ORGANIZATION"]


def test_semantic_extraction_batches_multiple_chunks() -> None:
    content = {
        "chunks": [
            {"chunk_index": 0, "entities": [{"name": "SERCOP"}], "relations": []},
            {"chunk_index": 1, "entities": [{"name": "Contrato"}], "relations": []},
        ]
    }
    client = SimpleNamespace(
        chat=SimpleNamespace(
            completions=SimpleNamespace(
                create=lambda **_kwargs: SimpleNamespace(
                    choices=[SimpleNamespace(message=SimpleNamespace(content=json.dumps(content)))]
                )
            )
        )
    )
    settings = SimpleNamespace(openrouter_api_key="test", openrouter_model="model")
    with patch("app.ingestion.entity_extractor.get_settings", return_value=settings):
        result = extract_semantic_graph_batch(["texto uno", "texto dos"], client=client)
    assert [[entity.name for entity in item.entities] for item in result] == [["SERCOP"], ["Contrato"]]


def test_semantic_batches_limit_concurrency_and_size(monkeypatch: pytest.MonkeyPatch) -> None:
    from app.workers import tasks

    calls: list[list[str]] = []
    active = 0
    peak = 0
    lock = Lock()

    def fake_extract(batch: list[str], *, client: object) -> list[SemanticExtraction]:
        nonlocal active, peak
        with lock:
            calls.append(batch)
            active += 1
            peak = max(peak, active)
        sleep(0.02)
        with lock:
            active -= 1
        return [SemanticExtraction() for _ in batch]

    monkeypatch.setattr(tasks, "extract_semantic_graph_batch", fake_extract)
    texts = [f"fragmento {index}" for index in range(33)]
    result, auth_failed = tasks._extract_semantic_batches(texts, client=object())

    assert not auth_failed
    assert len(result) == len(texts)
    assert [len(batch) for batch in calls] == [8, 8, 8, 8, 1]
    assert peak <= 3


def test_semantic_401_uses_one_fallback_for_the_document(monkeypatch: pytest.MonkeyPatch) -> None:
    from app.workers import tasks

    calls = 0

    def reject_once(batch: list[str], *, client: object) -> list[SemanticExtraction]:
        nonlocal calls
        calls += 1
        raise SemanticAuthenticationError("401")

    monkeypatch.setattr(tasks, "extract_semantic_graph_batch", reject_once)
    result, auth_failed = tasks._extract_semantic_batches(["a"] * 20, client=object())

    assert auth_failed
    assert calls == 1
    assert all(not extraction.entities for extraction in result)


def test_neo4j_store_batches_writes_and_preserves_relation_provenance(monkeypatch: pytest.MonkeyPatch) -> None:
    from app.storage.neo4j_graph import NEO4J_QUERY_TIMEOUT_S, Neo4jStore

    calls: list[tuple[str, dict[str, object]]] = []

    class FakeResult:
        def consume(self) -> None:
            return None

    class FakeSession:
        def __enter__(self) -> "FakeSession":
            return self

        def __exit__(self, *_args: object) -> None:
            return None

        def run(self, query: str, **params: object) -> FakeResult:
            calls.append((query, params))
            return FakeResult()

    class FakeDriver:
        def session(self) -> FakeSession:
            return FakeSession()

        def close(self) -> None:
            return None

    monkeypatch.setattr(
        "app.storage.neo4j_graph.get_settings",
        lambda: SimpleNamespace(
            neo4j_uri="bolt://test",
            neo4j_user="user",
            neo4j_password="test-password",  # noqa: S106
        ),
    )
    monkeypatch.setattr("app.storage.neo4j_graph.GraphDatabase.driver", lambda *_args, **_kwargs: FakeDriver())
    entities = [{"name": "SERCOP"}, {"name": "Proveedor"}] + [
        {"name": f"Entidad {index}"} for index in range(249)
    ]

    store = Neo4jStore()
    store.store_document_entities(
        1,
        7,
        entities,
        [
            {
                "source": "SERCOP",
                "target": "Proveedor",
                "relation_type": "REGULA",
                "evidence": "texto",
                "chunk_index": 2,
                "page_number": 3,
                "confidence": 0.8,
            }
        ],
        [{"chunk_index": 2, "page_number": 3, "source_text": "texto"}],
    )

    assert len(calls) == 5  # documento, fragmentos, dos lotes de entidades y relaciones
    assert [len(params["rows"]) for query, params in calls if "MERGE (entity:Entity" in query] == [250, 1]
    relation_query, relation_params = calls[-1]
    assert "relation.source_text = row.evidence" in relation_query
    assert relation_params["rows"][0]["page_number"] == 3
    assert all(params["timeout"] == NEO4J_QUERY_TIMEOUT_S for _query, params in calls)


def test_index_document_transitions_to_vector_ready_before_graph(monkeypatch: pytest.MonkeyPatch) -> None:
    from app.workers import tasks

    states: list[str | None] = []
    monkeypatch.setattr(
        tasks,
        "_update_document_observability",
        lambda _id, **kwargs: states.append(kwargs.get("status")),
    )
    monkeypatch.setattr(tasks, "extract_pages", lambda _path: ["page"])
    chunk = SimpleNamespace(text="contenido", metadata={"chunk_index": 0, "page_number": 1})
    monkeypatch.setattr(tasks, "Chunker", lambda: SimpleNamespace(chunk_pages=lambda *_args: [chunk]))
    monkeypatch.setattr(tasks, "Embedder", lambda: SimpleNamespace(embed_texts=lambda _texts: [[0.1] * 1536]))
    monkeypatch.setattr(tasks, "create_semantic_client", lambda: None)
    monkeypatch.setattr(tasks, "delete_document_chunks", lambda *_args: None)
    monkeypatch.setattr(tasks, "upsert_chunks", lambda *_args: None)

    class FakeS3:
        def download(self, _key: str, path: Path) -> None:
            path.write_text("contenido", encoding="utf-8")

    class FakeGraph:
        def store_document_entities(self, *_args: object) -> None:
            return None

        def close(self) -> None:
            return None

    class FakeSession:
        def __enter__(self) -> "FakeSession":
            return self

        def __exit__(self, *_args: object) -> None:
            return None

    monkeypatch.setattr(tasks, "S3Store", FakeS3)
    monkeypatch.setattr("app.storage.neo4j_graph.Neo4jStore", FakeGraph)
    monkeypatch.setattr("app.db.session.SessionLocal", lambda: FakeSession())

    result = tasks.index_document.run(1, 1, "key", "prueba.txt")

    assert result["status"] == "ready"
    assert states.index("vector_ready") < states.index("graph_processing") < states.index("ready")


def test_langgraph_flow_returns_warning_without_sources() -> None:
    from app.orchestration.langgraph_flow import run_query_flow

    with patch("app.orchestration.langgraph_flow._QUERY_GRAPH", autospec=True) as mock_graph:
        mock_graph.invoke.return_value = {
            "question": "q",
            "organization_id": 1,
            "chunks": [],
            "entities": [],
            "answer": "",
            "warning": "La fuente no contiene información suficiente para responder con precisión.",
            "citations": [],
        }
        result = run_query_flow("¿qué dice?", 1)
        assert result["warning"]
        assert result["answer"] == ""


def test_expand_collects_entities_from_neo4j_evidence(monkeypatch) -> None:
    from app.orchestration import langgraph_flow

    class FakeGraph:
        def expand_context_evidence(self, *_args: object, **_kwargs: object) -> list[dict[str, object]]:
            return [
                {"source": "Proveedor", "target": "Subasta inversa"},
                {"source": "Subasta inversa", "target": "SERCOP"},
            ]

        def close(self) -> None:
            return None

    monkeypatch.setattr(
        "app.ingestion.entity_extractor.extract_entities",
        lambda *_args, **_kwargs: ["subasta"],
    )
    monkeypatch.setattr("app.storage.neo4j_graph.Neo4jStore", FakeGraph)

    result = langgraph_flow._expand(
        {
            "question": "¿Qué es una subasta?",
            "organization_id": 1,
            "chunks": [{"content": "x"}],
        }
    )

    assert result["entities"] == ["Proveedor", "Subasta inversa", "SERCOP"]


def test_langgraph_flow_generates_with_citations() -> None:
    from app.orchestration.langgraph_flow import run_query_flow

    with patch("app.orchestration.langgraph_flow._QUERY_GRAPH", autospec=True) as mock_graph:
        mock_graph.invoke.return_value = {
            "question": "q",
            "organization_id": 1,
            "chunks": [{"content": "src"}],
            "entities": [],
            "answer": "Respuesta con cita [1]",
            "citations": ["1"],
            "warning": None,
        }
        result = run_query_flow("¿qué dice?", 1)
        assert result["answer"] == "Respuesta con cita [1]"
        assert result["citations"] == ["1"]
        assert result["warning"] is None


def test_query_router_calls_flow_and_logs(client, db_session) -> None:
    from unittest.mock import patch

    with patch("app.api.routes.queries.run_query_flow") as mock_flow:
        mock_flow.return_value = {
            "answer": "Respuesta [1]",
            "warning": None,
            "citations": ["1"],
            "question": "q",
            "organization_id": 1,
            "chunks": [{"content": "x"}],
            "entities": [],
        }
        token = client.post("/auth/google", json={"email": "qa@test.dev"}).json()["access_token"]
        org_id = client.post(
            "/organizations", json={"name": "QA Org"}, headers={"Authorization": f"Bearer {token}"}
        ).json()["id"]
        r = client.post(
            f"/organizations/{org_id}/queries",
            json={"question": "¿qué dice?"},
            headers={"Authorization": f"Bearer {token}"},
        )
        assert r.status_code == 200
        body = r.json()
        assert body["answer"] == "Respuesta [1]"
        assert body["citations"] == ["1"]
