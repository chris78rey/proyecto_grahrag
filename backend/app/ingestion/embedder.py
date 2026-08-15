"""Embeddings vía OpenAI o OpenRouter (ADR-0008).

Prioridad: si OPENAI_API_KEY existe → OpenAI. Si no y OPENROUTER_API_KEY
existe → OpenRouter (el modelo de embeddings debe estar disponible allí;
text-embedding-3-small lo está). El vector siempre es 1536 dims.
"""
from openai import OpenAI

from app.core.config import get_settings

_OPENROUTER_BASE_URL = "https://openrouter.ai/api/v1"


class Embedder:
    def __init__(self) -> None:
        settings = get_settings()
        if settings.openai_api_key:
            self._client = OpenAI(api_key=settings.openai_api_key, timeout=30.0, max_retries=1)
        elif settings.openrouter_api_key:
            self._client = OpenAI(
                base_url=_OPENROUTER_BASE_URL,
                api_key=settings.openrouter_api_key,
                timeout=30.0,
                max_retries=1,
            )
        else:
            self._client = None
        self._model = settings.openai_embedding_model
        self._dimensions = 1536  # text-embedding-3-small

    def embed_texts(self, texts: list[str]) -> list[list[float]]:
        if self._client is None:
            raise RuntimeError(
                "Sin credenciales de embeddings: configura OPENAI_API_KEY "
                "o OPENROUTER_API_KEY en backend/.env"
            )
        response = self._client.embeddings.create(model=self._model, input=texts)
        return [item.embedding for item in response.data]

    def embed_query(self, text: str) -> list[float]:
        return self.embed_texts([text])[0]
