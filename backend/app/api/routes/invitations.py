"""Rutas de invitaciones (sin prefijo): aceptación por token con expiración."""
from datetime import UTC, datetime

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.api.deps import get_current_user
from app.db.session import get_db
from app.models import (
    Invitation,
    InvitationStatus,
    Organization,
    OrganizationMember,
    User,
)
from app.schemas.auth import UserOut

router = APIRouter(prefix="/invitations", tags=["invitations"])


class InvitationOrgOut(UserOut):
    id: int
    name: str
    plan: str

    model_config = {"from_attributes": True}


@router.post("/{token}/accept")
def accept_invitation(
    token: str,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> dict[str, object]:
    """Acepta una invitación: crea la membresía y marca la invitación como aceptada."""
    inv = db.scalar(select(Invitation).where(Invitation.token == token))
    if inv is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Invitación no encontrada")
    if inv.status == InvitationStatus.ACCEPTED:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Invitación ya usada")
    now = datetime.now(UTC)
    if inv.expires_at.tzinfo is None:
        now = now.replace(tzinfo=None)
    if inv.expires_at < now:
        inv.status = InvitationStatus.EXPIRED
        db.commit()
        raise HTTPException(status_code=status.HTTP_410_GONE, detail="Invitación expirada")
    if user.email.lower() != inv.email.lower():
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Invitación para otro email")

    existing = db.scalar(
        select(OrganizationMember).where(
            OrganizationMember.organization_id == inv.organization_id,
            OrganizationMember.user_id == user.id,
        )
    )
    if existing is None:
        db.add(OrganizationMember(organization_id=inv.organization_id, user_id=user.id, role=inv.role))
    inv.status = InvitationStatus.ACCEPTED
    db.commit()

    org = db.get(Organization, inv.organization_id)
    if org is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Organización no encontrada")
    return {"id": org.id, "name": org.name, "plan": org.plan.value}
