"""Bot de Telegram: canal de consulta del asistente (componente experiencia-cliente.bot-telegram, ADR-0007).

Comandos:
  /start <token>  — vincula el chat a tu cuenta GrahRAG
  /quota          — consultas restantes del mes en tu organización
  cualquier texto — consulta GraphRAG (necesita /start previo y una organización)
"""
import requests
from sqlalchemy import select

from app.core.config import get_settings
from app.models import OrganizationMember, User


class TelegramBot:
    def __init__(self, token: str | None = None) -> None:
        settings = get_settings()
        self._token = token or settings.telegram_bot_token

    def handle_update(self, message_text: str, telegram_id: str, db: object) -> str:
        """Procesa un mensaje. `db` es una Session SQLAlchemy."""
        if self._token is None:
            return "Bot no configurado (falta TELEGRAM_BOT_TOKEN)."

        text = (message_text or "").strip()
        if text.startswith("/start"):
            return self._handle_start(text, telegram_id, db)
        if text.startswith("/quota"):
            return self._handle_quota(telegram_id, db)

        user = db.scalar(select(User).where(User.telegram_id == telegram_id))
        if user is None:
            return "Aún no estás vinculado. En la web: Cuenta → Vincular Telegram, y luego envía /start <token>."
        membership = db.scalar(
            select(OrganizationMember).where(OrganizationMember.user_id == user.id)
        )
        if membership is None:
            return "Tu cuenta no pertenece a ninguna organización."
        return self._handle_query(text, membership.organization_id, user.id, db)

    def _handle_start(self, text: str, telegram_id: str, db: object) -> str:
        parts = text.split()
        if len(parts) < 2:
            return "Uso: /start <token>. Genera el token en la web (Cuenta → Vincular Telegram)."
        from app.services.telegram_link import bind_telegram

        try:
            user = bind_telegram(db, parts[1], telegram_id)  # type: ignore[arg-type]
            return f"Vinculado correctamente: {user.email}"
        except ValueError as exc:
            return str(exc)

    def _handle_quota(self, telegram_id: str, db: object) -> str:
        from app.services.quotas import plan_quota, queries_used_this_month, subscription_status

        user = db.scalar(select(User).where(User.telegram_id == telegram_id))
        if user is None:
            return "No vinculado. Usa /start <token>."
        membership = db.scalar(select(OrganizationMember).where(OrganizationMember.user_id == user.id))
        if membership is None:
            return "No perteneces a ninguna organización."
        org = db.get(type(membership.organization), membership.organization_id)
        used = queries_used_this_month(org.id, db)  # type: ignore[attr-defined]
        limit = plan_quota(org.plan)  # type: ignore[attr-defined]
        status = subscription_status(org, db)  # type: ignore[arg-type]
        return f"Cuota {org.plan}: {used}/{limit} consultas usadas. Estado: {status}."  # type: ignore[attr-defined]

    def _handle_query(self, question: str, organization_id: int, user_id: int, db: object) -> str:
        from app.models import Organization, QueryLog
        from app.orchestration.langgraph_flow import run_query_flow
        from app.services.quotas import can_query

        org = db.get(Organization, organization_id)
        if org is None:
            return "Organización no encontrada."
        if not can_query(org, db):  # type: ignore[arg-type]
            return "Suscripción vencida: modo solo lectura. Renueva tu plan en la web."
        result = run_query_flow(question, organization_id)
        db.add(
            QueryLog(
                organization_id=organization_id,
                user_id=user_id,
                question=question,
                answer=result.get("answer"),
                citations=result.get("citations"),
                warning=result.get("warning"),
            )
        )
        db.commit()  # type: ignore[attr-defined]

        answer = result.get("answer") or ""
        warning = result.get("warning")
        citations = result.get("citations") or []
        parts = [answer]
        if citations:
            parts.append("Fuentes: " + " ".join(f"[{c}]" for c in citations))
        if warning:
            parts.append(f"⚠ {warning}")
        return "\n".join(p for p in parts if p)

    def send_message(self, chat_id: str, text: str) -> None:
        if self._token is None:
            return
        requests.post(
            f"https://api.telegram.org/bot{self._token}/sendMessage",
            json={"chat_id": chat_id, "text": text},
            timeout=10,
        )

    def poll_forever(self) -> None:
        """Polling simple para desarrollo. En producción se usa webhook."""
        if self._token is None:
            raise RuntimeError("TELEGRAM_BOT_TOKEN no configurado")
        from app.db.session import SessionLocal

        offset = 0
        while True:
            updates = requests.get(
                f"https://api.telegram.org/bot{self._token}/getUpdates",
                params={"offset": offset, "timeout": 30},
                timeout=40,
            ).json().get("result", [])
            for update in updates:
                offset = update["update_id"] + 1
                message = update.get("message")
                if not message or "text" not in message:
                    continue
                chat_id = str(message["chat"]["id"])
                with SessionLocal() as db:
                    reply = self.handle_update(message["text"], chat_id, db)
                self.send_message(chat_id, reply)
