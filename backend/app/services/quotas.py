"""Servicio de cuotas por plan y almacenamiento (básico ilimitado, 500/1000, 1 GB)."""
from datetime import date

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.core.config import get_settings
from app.models import Document, Organization, PlanType, QueryLog, Subscription, SubscriptionStatus


def plan_quota(plan: PlanType) -> int:
    s = get_settings()
    return {
        PlanType.FREE: s.plan_free_queries,
        PlanType.INTERMEDIATE: s.plan_intermediate_queries,
        PlanType.PLUS: s.plan_plus_queries,
    }[plan]


def subscription_status(org: Organization, db: Session) -> SubscriptionStatus:
    sub = db.scalar(select(Subscription).where(Subscription.organization_id == org.id))
    if sub is None:
        return SubscriptionStatus.ACTIVE
    if sub.grace_until and date.today() <= sub.grace_until:
        return SubscriptionStatus.GRACE
    if sub.current_period_end and date.today() > sub.current_period_end:
        return SubscriptionStatus.READ_ONLY
    return sub.status


def can_query(org: Organization, db: Session) -> bool:
    """READ_ONLY/SUSPENDED bloquean consultas; GRACE permite leer cuota pero no consultar."""
    status = subscription_status(org, db)
    if status in (SubscriptionStatus.READ_ONLY, SubscriptionStatus.SUSPENDED):
        return False
    if status == SubscriptionStatus.GRACE:
        return False
    return True


def queries_used_this_month(org_id: int, db: Session) -> int:
    return int(
        db.scalar(select(func.count(QueryLog.id)).where(QueryLog.organization_id == org_id))
        or 0
    )


def check_query_quota(org: Organization, db: Session) -> None:
    from fastapi import HTTPException, status

    if not can_query(org, db):
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Suscripción vencida: modo solo lectura")
    used = queries_used_this_month(org.id, db)
    limit = plan_quota(org.plan)
    # El plan básico usa 0 como sentinel de cuota ilimitada.
    if limit > 0 and used >= limit:
        detail = f"Cuota mensual agotada ({limit} consultas)"
        raise HTTPException(status_code=status.HTTP_429_TOO_MANY_REQUESTS, detail=detail)


def storage_used_bytes(org_id: int, db: Session) -> int:
    total = select(func.coalesce(func.sum(Document.size_bytes), 0)).where(Document.organization_id == org_id)
    return int(db.scalar(total) or 0)


def check_storage_quota(org: Organization, db: Session, additional_bytes: int) -> None:
    from fastapi import HTTPException, status

    used = storage_used_bytes(org.id, db)
    if used + additional_bytes > org.storage_limit_bytes:
        detail = "Cuota de almacenamiento superada (1 GB)"
        raise HTTPException(status_code=status.HTTP_413_CONTENT_TOO_LARGE, detail=detail)
