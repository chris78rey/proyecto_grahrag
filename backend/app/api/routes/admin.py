"""Rutas de superadministración: tenants, pagos y configuración de modelos (sin leer fuentes)."""
from datetime import date, timedelta

from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.api.deps import require_superadmin
from app.db.session import get_db
from app.models import (
    Organization,
    PaymentProof,
    PaymentStatus,
    PlanType,
    Subscription,
    SubscriptionStatus,
    User,
)

router = APIRouter(prefix="/admin", tags=["admin"])


class ApprovePaymentRequest(BaseModel):
    months: int = 1


class TenantOut(BaseModel):
    id: int
    name: str
    plan: PlanType

    model_config = {"from_attributes": True}


class PaymentOut(BaseModel):
    id: int
    organization_id: int
    reference: str | None
    status: PaymentStatus
    submitted_by: int

    model_config = {"from_attributes": True}


@router.get("/tenants", response_model=list[TenantOut])
def list_tenants(db: Session = Depends(get_db), admin: User = Depends(require_superadmin)) -> list[Organization]:
    return db.scalars(select(Organization)).all()


@router.get("/payments", response_model=list[PaymentOut])
def list_payments(db: Session = Depends(get_db), admin: User = Depends(require_superadmin)) -> list[PaymentProof]:
    return db.scalars(select(PaymentProof).order_by(PaymentProof.created_at.desc())).all()


@router.post("/payments/{payment_id}/approve")
def approve_payment(
    payment_id: int,
    body: ApprovePaymentRequest,
    db: Session = Depends(get_db),
    admin: User = Depends(require_superadmin),
) -> dict[str, object]:
    proof = db.get(PaymentProof, payment_id)
    if proof is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Comprobante no encontrado")
    proof.status = PaymentStatus.APPROVED
    proof.reviewed_by = admin.id

    sub = db.get(Subscription, proof.subscription_id)
    if sub is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Suscripción no encontrada")

    today = date.today()
    start = sub.current_period_end if sub.current_period_end and sub.current_period_end > today else today
    sub.current_period_start = start
    sub.current_period_end = start + timedelta(days=30 * body.months)
    sub.grace_until = None
    sub.status = SubscriptionStatus.ACTIVE

    org = db.get(Organization, sub.organization_id)
    if org is not None:
        org.plan = sub.plan

    db.commit()
    return {"status": "approved", "period_end": str(sub.current_period_end)}
