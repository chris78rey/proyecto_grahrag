"""Vinculación de Telegram a identidad existente vía token (ADR-0007).

Flujo: el usuario genera un link token en la web (`/auth/telegram/link`),
lo envía al bot (`/start <token>`), y el bot lo asocia a su telegram_id.
"""
import secrets
from datetime import UTC, datetime, timedelta

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models import TelegramLink, User


def _utcnow() -> datetime:
    return datetime.now(UTC)


def _is_expired(expires_at: datetime) -> bool:
    now = _utcnow()
    if expires_at.tzinfo is None:
        now = now.replace(tzinfo=None)  # SQLite devuelve naive
    return expires_at < now


def create_link_token(db: Session, user: User) -> str:
    token = secrets.token_urlsafe(32)
    db.add(
        TelegramLink(
            user_id=user.id,
            token=token,
            expires_at=_utcnow() + timedelta(minutes=10),
        )
    )
    db.commit()
    return token


def bind_telegram(db: Session, token: str, telegram_id: str) -> User:
    link = db.scalar(select(TelegramLink).where(TelegramLink.token == token))
    if link is None:
        raise ValueError("Token de vinculación inválido")
    if _is_expired(link.expires_at):
        raise ValueError("Token de vinculación expirado (vuelve a generarlo en la web)")
    user = db.get(User, link.user_id)
    if user is None:
        raise ValueError("Usuario de vinculación no existe")
    user.telegram_id = telegram_id
    db.commit()
    return user
