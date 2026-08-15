"""Rutas de documentos: subida, listado y eliminación (multi-tenant, ADR-0001)."""
from pathlib import Path
from uuid import uuid4

from fastapi import APIRouter, Depends, File, HTTPException, UploadFile, status
from pydantic import BaseModel
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.api.deps import require_org_role
from app.core.config import get_settings
from app.db.session import get_db
from app.ingestion.text_extractor import SUPPORTED_EXTENSIONS
from app.models import Document, Organization, OrganizationMember, OrgRole, User
from app.services.quotas import check_storage_quota
from app.storage.s3_store import S3Store

router = APIRouter(prefix="/organizations/{organization_id}/documents", tags=["documents"])


class DocumentOut(BaseModel):
    id: int
    filename: str
    content_type: str
    size_bytes: int
    status: str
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
