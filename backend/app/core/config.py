"""Configuración central del backend (Pydantic Settings)."""
from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    app_name: str = "GrahRAG Backend"
    environment: str = "development"
    debug: bool = False

    cors_origins: list[str] = [
        "http://localhost:3000",
        "http://127.0.0.1:3000",
    ]

    database_url: str = "postgresql+psycopg://grahrag:grahrag@localhost:5432/grahrag"
    redis_url: str = "redis://localhost:6379/0"

    jwt_secret: str = "cambiar-en-produccion"  # noqa: S105 — default dev, se sobreescribe con .env
    jwt_algorithm: str = "HS256"
    jwt_expires_minutes: int = 60 * 24  # 24h

    google_client_id: str | None = None
    google_client_secret: str | None = None

    openrouter_api_key: str | None = None
    openrouter_model: str = "openai/gpt-4o-mini"
    openrouter_fallback_model: str = "anthropic/claude-3.5-haiku"
    openai_api_key: str | None = None
    openai_embedding_model: str = "text-embedding-3-small"

    neo4j_uri: str = "bolt://localhost:7687"
    neo4j_user: str = "neo4j"
    neo4j_password: str = "grahrag-neo4j"  # noqa: S105 — default dev, se sobreescribe con .env

    s3_endpoint_url: str | None = None
    s3_access_key: str | None = None
    s3_secret_key: str | None = None
    s3_bucket_documents: str = "grahrag-documents"

    smtp_host: str | None = None
    smtp_port: int = 587
    smtp_user: str | None = None
    smtp_password: str | None = None
    mail_from: str = "noreply@grahrag.local"

    # 0 significa ilimitado para el plan básico durante las pruebas.
    plan_free_queries: int = 0
    plan_intermediate_queries: int = 500
    plan_plus_queries: int = 1000

    # Capacidad común
    storage_limit_bytes: int = 1 * 1024 * 1024 * 1024  # 1 GB
    max_document_bytes: int = 25 * 1024 * 1024  # 25 MB
    grace_period_days: int = 7

    # Retención
    retention_conversations_days: int = 30

    # Telegram
    telegram_bot_token: str | None = None


@lru_cache
def get_settings() -> Settings:
    return Settings()
