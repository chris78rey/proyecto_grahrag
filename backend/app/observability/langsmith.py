"""Integración con LangSmith: trazabilidad y telemetría (componente observabilidad.langsmith)."""
from langsmith import Client

from app.core.config import get_settings


class LangSmithTracer:
    def __init__(self) -> None:
        settings = get_settings()
        self._client = Client() if settings.openrouter_api_key else None

    def trace_query(self, organization_id: int, run_type: str, question: str) -> None:
        """Registra una traza de consulta en LangSmith. No-op si LangSmith no está configurado."""
        if self._client is None:
            return
        self._client.create_run(
            name="graphrag_query",
            run_type=run_type,
            inputs={"organization_id": organization_id, "question": question},
        )
