"""Tests de la Fase 2: extracción de texto, entidades, y flujo LangGraph (con mocks)."""
from pathlib import Path
from unittest.mock import patch

import pytest

from app.ingestion.entity_extractor import extract_entities, extract_relations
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
