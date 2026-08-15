"""Schemas Pydantic para auth y usuarios."""
from datetime import datetime

from pydantic import BaseModel, EmailStr


class MagicLinkRequest(BaseModel):
    email: EmailStr


class MagicLinkResponse(BaseModel):
    message: str = "Si el email existe, se envió un enlace de acceso."


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"  # noqa: S105 — constante de protocolo OAuth2


class UserOut(BaseModel):
    id: int
    email: EmailStr
    is_superadmin: bool
    created_at: datetime

    model_config = {"from_attributes": True}
