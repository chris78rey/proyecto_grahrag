"""Tests del servicio de cuotas: básico ilimitado, 500/1000 consultas, gracia y 1 GB."""
from datetime import date, timedelta

import pytest
from fastapi import HTTPException
from sqlalchemy.orm import Session

from app.models import (
    Document,
    Organization,
    PlanType,
    QueryLog,
    Subscription,
    SubscriptionStatus,
    User,
)
from app.services.quotas import can_query, check_query_quota, check_storage_quota, plan_quota, subscription_status


def _make_org(db: Session, plan: PlanType = PlanType.FREE) -> Organization:
    org = Organization(name="Test", plan=plan)
    db.add(org)
    db.flush()
    db.add(Subscription(organization_id=org.id, plan=plan, status=SubscriptionStatus.ACTIVE))
    db.commit()
    db.refresh(org)
    return org


def test_plan_quotas() -> None:
    assert plan_quota(PlanType.FREE) == 0
    assert plan_quota(PlanType.INTERMEDIATE) == 500
    assert plan_quota(PlanType.PLUS) == 1000


def test_free_plan_is_unlimited(db_session: Session) -> None:
    org = _make_org(db_session, PlanType.FREE)
    user = User(email="u@test.dev")
    db_session.add(user)
    db_session.flush()
    for _ in range(100):
        db_session.add(QueryLog(organization_id=org.id, user_id=user.id, question="q"))
    db_session.commit()

    check_query_quota(org, db_session)  # El básico no se bloquea por cantidad de consultas.


def test_limited_plan_blocked_at_limit(db_session: Session) -> None:
    org = _make_org(db_session, PlanType.INTERMEDIATE)
    user = User(email="u2@test.dev")
    db_session.add(user)
    db_session.flush()
    for _ in range(500):
        db_session.add(QueryLog(organization_id=org.id, user_id=user.id, question="q"))
    db_session.commit()

    with pytest.raises(HTTPException) as exc:
        check_query_quota(org, db_session)  # 500 usadas = límite → debe lanzar
    assert exc.value.status_code == 429


def test_query_allowed_under_limit(db_session: Session) -> None:
    org = _make_org(db_session, PlanType.PLUS)
    check_query_quota(org, db_session)  # 0 usadas, límite 1000 → pasa


def test_expired_subscription_is_read_only(db_session: Session) -> None:
    org = _make_org(db_session)
    sub = db_session.query(Subscription).filter_by(organization_id=org.id).one()
    sub.current_period_end = date.today() - timedelta(days=1)
    db_session.commit()

    assert can_query(org, db_session) is False
    assert subscription_status(org, db_session) == SubscriptionStatus.READ_ONLY


def test_grace_period_allows_read_only_blocks_queries(db_session: Session) -> None:
    org = _make_org(db_session)
    sub = db_session.query(Subscription).filter_by(organization_id=org.id).one()
    sub.grace_until = date.today() + timedelta(days=5)
    db_session.commit()

    assert subscription_status(org, db_session) == SubscriptionStatus.GRACE
    assert can_query(org, db_session) is False


def test_storage_quota_blocks_second_gb(db_session: Session) -> None:
    org = _make_org(db_session)
    db_session.add(
        Document(
            organization_id=org.id,
            filename="a.pdf",
            content_type="application/pdf",
            size_bytes=org.storage_limit_bytes,  # ya lleno
            storage_key="k1",
        )
    )
    db_session.commit()

    with pytest.raises(HTTPException) as exc:
        check_storage_quota(org, db_session, additional_bytes=1)  # 1 byte extra → lanza
    assert exc.value.status_code == 413


def test_storage_quota_allows_under_limit(db_session: Session) -> None:
    org = _make_org(db_session)
    check_storage_quota(org, db_session, additional_bytes=1024)  # 1 KB → pasa
