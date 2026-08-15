"""Almacenamiento S3-compatible de documentos originales (componente infraestructura-operacion.s3-documentos).

Modo local (dev): sin credenciales S3 configuradas, guarda en data/documents/
para permitir desarrollo sin infraestructura. En producción se configura S3 real.
"""
from pathlib import Path

from app.core.config import get_settings

_LOCAL_ROOT = Path("data/documents")


class S3Store:
    def __init__(self) -> None:
        settings = get_settings()
        self._bucket = settings.s3_bucket_documents
        self._s3_enabled = bool(settings.s3_endpoint_url and settings.s3_access_key)

        if self._s3_enabled:
            import boto3

            self._client = boto3.client(
                "s3",
                endpoint_url=settings.s3_endpoint_url,
                aws_access_key_id=settings.s3_access_key,
                aws_secret_access_key=settings.s3_secret_key,
            )
        else:
            self._client = None

    def upload(self, key: str, file_path: Path) -> None:
        if self._client is None:
            dest = _LOCAL_ROOT / self._bucket / key
            dest.parent.mkdir(parents=True, exist_ok=True)
            dest.write_bytes(file_path.read_bytes())
            return
        self._client.upload_file(str(file_path), self._bucket, key)

    def download(self, key: str, destination: Path) -> None:
        if self._client is None:
            src = _LOCAL_ROOT / self._bucket / key
            destination.write_bytes(src.read_bytes())
            return
        self._client.download_file(self._bucket, key, str(destination))

    def delete(self, key: str) -> None:
        if self._client is None:
            (_LOCAL_ROOT / self._bucket / key).unlink(missing_ok=True)
            return
        self._client.delete_object(Bucket=self._bucket, Key=key)
