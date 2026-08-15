"""Rutas de organizaciones: alta, miembros, invitaciones y suscripción (ADR-0001/0002)."""
from datetime import UTC, datetime, timedelta

from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel, EmailStr
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.api.deps import generate_invitation_token, get_current_user, require_org_role
from app.db.session import get_db
from app.models import (
    Invitation,
    InvitationStatus,
    Organization,
    OrganizationMember,
    OrgRole,
    PaymentProof,
    PaymentStatus,
    PlanType,
    Subscription,
    SubscriptionStatus,
    User,
)
from app.schemas.auth import UserOut
from app.services.email import EmailPayload, email_service

router = APIRouter(prefix="/organizations", tags=["organizations"])


class OrganizationCreate(BaseModel):
    name: str


class OrganizationOut(BaseModel):
    id: int
    name: str
    plan: PlanType

    model_config = {"from_attributes": True}


class InviteRequest(BaseModel):
    email: EmailStr
    role: OrgRole = OrgRole.MEMBER


class InviteOut(BaseModel):
    id: int
    email: str
    role: OrgRole
    status: InvitationStatus
    token: str
    expires_at: datetime

    model_config = {"from_attributes": True}


class PaymentProofCreate(BaseModel):
    reference: str


class MemberOut(BaseModel):
    user: UserOut
    role: OrgRole


@router.get("", response_model=list[OrganizationOut])
def list_organizations(
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> list[Organization]:
    return list(
        db.scalars(
            select(Organization)
            .join(OrganizationMember, OrganizationMember.organization_id == Organization.id)
            .where(OrganizationMember.user_id == user.id)
        )
    )


@router.post("", response_model=OrganizationOut, status_code=status.HTTP_201_CREATED)
def create_organization(
    body: OrganizationCreate,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> Organization:
    org = Organization(name=body.name, plan=PlanType.FREE)
    db.add(org)
    db.flush()
    db.add(OrganizationMember(organization_id=org.id, user_id=user.id, role=OrgRole.OWNER))
    db.add(Subscription(organization_id=org.id, plan=PlanType.FREE, status=SubscriptionStatus.ACTIVE))
    db.commit()
    db.refresh(org)
    return org


@router.get("/{organization_id}/members", response_model=list[MemberOut])
def list_members(
    context: tuple[User, Organization, OrganizationMember] = Depends(require_org_role(OrgRole.OWNER, OrgRole.ADMIN)),
    db: Session = Depends(get_db),
) -> list[MemberOut]:
    _user, org, _membership = context
    rows = db.scalars(
        select(OrganizationMember).where(OrganizationMember.organization_id == org.id)
    ).all()
    return [MemberOut(user=UserOut.model_validate(m.user), role=m.role) for m in rows]


@router.post("/{organization_id}/invitations", response_model=InviteOut, status_code=status.HTTP_201_CREATED)
def invite_member(
    body: InviteRequest,
    context: tuple[User, Organization, OrganizationMember] = Depends(require_org_role(OrgRole.OWNER, OrgRole.ADMIN)),
    db: Session = Depends(get_db),
) -> Invitation:
    _user, org, _membership = context
    existing = db.scalar(
        select(OrganizationMember).join(User).where(
            OrganizationMember.organization_id == org.id,
            User.email == body.email.lower(),
        )
    )
    if existing is not None:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="El usuario ya es miembro")
    inv = Invitation(
        organization_id=org.id,
        email=body.email.lower(),
        token=generate_invitation_token(),
        role=body.role,
        expires_at=datetime.now(UTC) + timedelta(days=7),
    )
    db.add(inv)
    db.commit()
    db.refresh(inv)

    accept_link = f"http://localhost:3000/invitations/{inv.token}/accept"
    email_service.send(
        EmailPayload(
            to=inv.email,
            subject=f"Te invitaron a {org.name} en GrahRAG",
            body_text=f"Acepta la invitación aquí: {accept_link}",
            body_html=f"<p>Acepta la invitación a <b>{org.name}</b>:</p>"
            f"<p><a href='{accept_link}'>Aceptar invitación</a></p>",
        )
    )
    return inv


@router.post("/{organization_id}/subscriptions/payment-proof")
def submit_payment_proof(
    body: PaymentProofCreate,
    context: tuple[User, Organization, OrganizationMember] = Depends(require_org_role(OrgRole.OWNER)),
    db: Session = Depends(get_db),
) -> dict[str, object]:
    user, org, _membership = context
    sub = db.scalar(select(Subscription).where(Subscription.organization_id == org.id))
    if sub is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Sin suscripción")
    proof = PaymentProof(
        subscription_id=sub.id,
        submitted_by=user.id,
        reference=body.reference,
        status=PaymentStatus.PENDING,
    )
    db.add(proof)
    db.commit()
    return {"status": "pending", "message": "Comprobante enviado para aprobación del superadministrador"}
