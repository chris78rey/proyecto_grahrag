"""Rutas de autenticación: magic-link por email + esqueleto Google OAuth."""
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.api.deps import get_current_user
from app.core.security import create_access_token
from app.db.session import get_db
from app.models import User
from app.schemas.auth import MagicLinkRequest, MagicLinkResponse, TokenResponse, UserOut
from app.services.email import EmailPayload, email_service

router = APIRouter(prefix="/auth", tags=["auth"])


@router.post("/email", response_model=MagicLinkResponse)
def request_magic_link(body: MagicLinkRequest, db: Session = Depends(get_db)) -> MagicLinkResponse:
    """Solicita un enlace de acceso por email. Siempre responde 200 para no filtrar emails."""
    user = db.scalar(select(User).where(User.email == body.email.lower()))
    if user is not None:
        token = create_access_token(str(user.id), {"purpose": "magic_link"})
        link = f"http://localhost:3000/auth/magic/{token}"
        email_service.send(
            EmailPayload(
                to=user.email,
                subject="Tu enlace de acceso a GrahRAG",
                body_text=f"Haz clic para entrar: {link}",
                body_html=f"<p><a href='{link}'>Entrar a GrahRAG</a></p>",
            )
        )
    return MagicLinkResponse()


@router.get("/magic/{token}", response_model=TokenResponse)
def verify_magic_link(token: str, db: Session = Depends(get_db)) -> TokenResponse:
    """Valida el token del magic-link y devuelve el access token de sesión."""
    from app.core.security import decode_access_token

    payload = decode_access_token(token)
    if payload is None or payload.get("purpose") != "magic_link" or "sub" not in payload:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Enlace inválido o expirado")
    user = db.get(User, int(payload["sub"]))
    if user is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Usuario no existe")
    return TokenResponse(access_token=create_access_token(str(user.id)))


@router.post("/google", response_model=TokenResponse)
def google_oauth_token(body: MagicLinkRequest, db: Session = Depends(get_db)) -> TokenResponse:
    """Esqueleto Google OAuth: en fase-producción se valida el id_token de Google.

    Temporalmente permite el flujo de desarrollo con email directo.
    """
    email = body.email.lower()
    user = db.scalar(select(User).where(User.email == email))
    if user is None:
        user = User(email=email)
        db.add(user)
        db.commit()
        db.refresh(user)
    token = create_access_token(str(user.id))
    return TokenResponse(access_token=token)


@router.get("/telegram/link", response_model=dict[str, str])
def telegram_link_token(
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> dict[str, str]:
    """Genera un token de vinculación de Telegram (expira en 10 min)."""
    from app.services.telegram_link import create_link_token

    token = create_link_token(db, user)
    return {"token": token, "instructions": f"Envía al bot: /start {token}"}


@router.get("/me", response_model=UserOut)
def me(user: User = Depends(get_current_user)) -> User:
    return user
