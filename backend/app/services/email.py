"""Servicio de email: SMTP real o transporte dev que loguea el contenido.

El transporte dev (sin SMTP_HOST configurado) escribe el email a un archivo
`data/outbox/` para poder probar el flujo sin infraestructura. ADR: acceso
por email con enlace, invitaciones por email con expiración.
"""
import smtplib
from dataclasses import dataclass
from email.message import EmailMessage
from pathlib import Path

from app.core.config import get_settings

_OUTBOX = Path("data/outbox")


@dataclass
class EmailPayload:
    to: str
    subject: str
    body_text: str
    body_html: str | None = None


class EmailService:
    def send(self, payload: EmailPayload) -> str:
        """Devuelve el identificador del envío (msg-id o ruta del archivo dev)."""
        settings = get_settings()
        if settings.smtp_host is None:
            return self._send_dev(payload)
        return self._send_smtp(payload, settings)

    def _send_dev(self, payload: EmailPayload) -> str:
        _OUTBOX.mkdir(parents=True, exist_ok=True)
        path = _OUTBOX / f"{payload.to.replace('@', '_at_')}-{len(list(_OUTBOX.glob('*'))):04d}.eml"
        msg = EmailMessage()
        msg["From"] = "dev@grahrag.local"
        msg["To"] = payload.to
        msg["Subject"] = payload.subject
        msg.set_content(payload.body_text)
        if payload.body_html:
            msg.add_alternative(payload.body_html, subtype="html")
        path.write_bytes(msg.as_bytes())
        return str(path)

    def _send_smtp(self, payload: EmailPayload, settings: object) -> str:
        from app.core.config import Settings

        s = settings
        assert isinstance(s, Settings)
        msg = EmailMessage()
        msg["From"] = s.mail_from
        msg["To"] = payload.to
        msg["Subject"] = payload.subject
        msg.set_content(payload.body_text)
        if payload.body_html:
            msg.add_alternative(payload.body_html, subtype="html")
        with smtplib.SMTP(s.smtp_host, s.smtp_port) as server:  # type: ignore[arg-type]
            server.starttls()
            if s.smtp_user:
                server.login(s.smtp_user, s.smtp_password or "")
            server.send_message(msg)
        return msg["Message-ID"] or "smtp"


email_service = EmailService()
