"""Rutas de documentos: subida, listado y eliminación (multi-tenant, ADR-0001)."""
import logging
from pathlib import Path
from uuid import uuid4

from fastapi import APIRouter, Depends, File, HTTPException, Response, UploadFile, status
from pydantic import BaseModel
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.api.deps import require_org_role
from app.core.config import get_settings
from app.db.session import get_db
from app.ingestion.text_extractor import SUPPORTED_EXTENSIONS
from app.models import Document, Organization, OrganizationMember, OrgRole, User
from app.services.quotas import check_storage_quota
from app.storage.neo4j_graph import Neo4jStore
from app.storage.postgres import delete_document_chunks
from app.storage.s3_store import S3Store

router = APIRouter(prefix="/organizations/{organization_id}/documents", tags=["documents"])
logger = logging.getLogger(__name__)


class DocumentOut(BaseModel):
    id: int
    filename: str
    content_type: str
    size_bytes: int
    status: str
    processing_stage: str | None = None
    error_type: str | None = None
    error_message: str | None = None
    timings: dict[str, object] | None = None
    created_at: object

    model_config = {"from_attributes": True}


@router.post("", response_model=DocumentOut, status_code=status.HTTP_201_CREATED)
async def upload_document(
    file: UploadFile = File(...),
    context: tuple[User, Organization, OrganizationMember] = Depends(
        require_org_role(OrgRole.OWNER, OrgRole.ADMIN)
    ),
    db: Session = Depends(get_db),
) -> Document:
    settings = get_settings()
    _user, org, _membership = context

    ext = Path(file.filename or "").suffix.lower()
    if ext not in SUPPORTED_EXTENSIONS:
        raise HTTPException(status_code=status.HTTP_415_UNSUPPORTED_MEDIA_TYPE, detail=f"Formato no soportado: {ext}")

    content = await file.read()
    if len(content) > settings.max_document_bytes:
        raise HTTPException(status_code=status.HTTP_413_CONTENT_TOO_LARGE, detail="Máximo 25 MB por archivo")

    check_storage_quota(org, db, len(content))

    key = f"orgs/{org.id}/docs/{uuid4().hex}{ext}"
    tmp = Path("tmp") / key
    tmp.parent.mkdir(parents=True, exist_ok=True)
    tmp.write_bytes(content)

    s3 = S3Store()
    s3.upload(key, tmp)
    tmp.unlink(missing_ok=True)

    doc = Document(
        organization_id=org.id,
        filename=file.filename or "documento",
        content_type=file.content_type or "application/octet-stream",
        size_bytes=len(content),
        storage_key=key,
        status="pending",
    )
    db.add(doc)
    db.commit()
    db.refresh(doc)

    from app.workers.tasks import index_document

    index_document.delay(document_id=doc.id, organization_id=org.id, storage_key=key, filename=doc.filename)
    return doc


@router.get("", response_model=list[DocumentOut])
def list_documents(
    context: tuple[User, Organization, OrganizationMember] = Depends(
        require_org_role(OrgRole.OWNER, OrgRole.ADMIN, OrgRole.MEMBER)
    ),
    db: Session = Depends(get_db),
) -> list[Document]:
    _user, org, _membership = context
    query = select(Document).where(Document.organization_id == org.id).order_by(Document.created_at.desc())
    return list(db.scalars(query))


@router.delete("/{document_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_document(
    document_id: int,
    context: tuple[User, Organization, OrganizationMember] = Depends(
        require_org_role(OrgRole.OWNER, OrgRole.ADMIN)
    ),
    db: Session = Depends(get_db),
) -> Response:
    _user, org, _membership = context
    document = db.scalar(
        select(Document).where(Document.id == document_id, Document.organization_id == org.id)
    )
    if document is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Documento no encontrado")

    document_storage_key = document.storage_key
    try:
        delete_document_chunks(db, org.id, document.id, commit=False)
        db.delete(document)
        db.commit()
    except Exception as exc:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="No se pudo completar la eliminación de la fuente",
        ) from exc

    # La base de datos es la fuente de verdad. Estas limpiezas no deben
    # revertir un borrado ya confirmado si un servicio externo no responde.
    try:
        neo4j = Neo4jStore()
        try:
            neo4j.delete_document(document_id, org.id)
        finally:
            neo4j.close()
    except Exception:
        logger.exception("No se pudo limpiar el documento %s en Neo4j", document_id)

    try:
        S3Store().delete(document_storage_key)
    except Exception:
        logger.exception("No se pudo limpiar el archivo del documento %s", document_id)

    return Response(status_code=status.HTTP_204_NO_CONTENT)
