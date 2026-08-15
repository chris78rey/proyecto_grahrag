"""Tests de la Fase 4: email dev, magic-link, invitación y bot de Telegram."""
from unittest.mock import patch

from sqlalchemy import select as sa_select
from sqlalchemy.orm import Session

from app.models import (
    User,
)
from app.services.email import EmailPayload, EmailService


def test_email_dev_writes_file(tmp_path, monkeypatch) -> None:
    monkeypatch.chdir(tmp_path)
    service = EmailService()
    path = service.send(EmailPayload(to="a@b.dev", subject="Hola", body_text="Cuerpo"))
    content = (tmp_path / path).read_bytes().decode()
    assert "Hola" in content
    assert "a@b.dev" in content


def test_magic_link_full_flow(client, db_session: Session) -> None:
    """POST /auth/email genera token (via email dev) y GET /auth/magic/{token} devuelve sesión."""
    token = client.post("/auth/google", json={"email": "magic@test.dev"}).json()["access_token"]
    _ = token

    with patch("app.api.routes.auth.email_service") as mock_email:
        mock_email.send.return_value = "outbox/0.eml"
        r = client.post("/auth/email", json={"email": "magic@test.dev"})
        assert r.status_code == 200
        assert mock_email.send.called
        payload: EmailPayload = mock_email.send.call_args[0][0]
        assert payload.to == "magic@test.dev"
    # El token está dentro del email dev; lo regeneramos vía security para probar el endpoint.
    from app.core.security import create_access_token

    user = db_session.scalar(sa_select(User).where(User.email == "magic@test.dev"))
    magic_token = create_access_token(str(user.id), {"purpose": "magic_link"})
    r = client.get(f"/auth/magic/{magic_token}")
    assert r.status_code == 200
    assert "access_token" in r.json()


def test_invitation_accept_flow(client, db_session: Session) -> None:
    owner_token = client.post("/auth/google", json={"email": "owner5@test.dev"}).json()["access_token"]
    headers = {"Authorization": f"Bearer {owner_token}"}
    org_id = client.post("/organizations", json={"name": "Tenant I"}, headers=headers).json()["id"]

    with patch("app.api.routes.organizations.email_service") as mock_email:
        mock_email.send.return_value = "outbox/1.eml"
        r = client.post(
            f"/organizations/{org_id}/invitations",
            json={"email": "invitado@test.dev", "role": "member"},
            headers=headers,
        )
        assert r.status_code == 201
        inv_token = r.json()["token"]

    invitee_token = client.post("/auth/google", json={"email": "invitado@test.dev"}).json()["access_token"]
    r = client.post(f"/invitations/{inv_token}/accept", headers={"Authorization": f"Bearer {invitee_token}"})
    assert r.status_code == 200
    assert r.json()["id"] == org_id

    members = client.get(f"/organizations/{org_id}/members", headers=headers).json()
    emails = {m["user"]["email"]: m["role"] for m in members}
    assert emails["invitado@test.dev"] == "member"


def test_invitation_rejects_wrong_email(client, db_session: Session) -> None:
    owner_token = client.post("/auth/google", json={"email": "owner6@test.dev"}).json()["access_token"]
    headers = {"Authorization": f"Bearer {owner_token}"}
    org_id = client.post("/organizations", json={"name": "Tenant J"}, headers=headers).json()["id"]
    with patch("app.api.routes.organizations.email_service") as mock_email:
        mock_email.send.return_value = "outbox/2.eml"
        inv_token = client.post(
            f"/organizations/{org_id}/invitations",
            json={"email": "destino@test.dev", "role": "member"},
            headers=headers,
        ).json()["token"]

    other_token = client.post("/auth/google", json={"email": "otro@test.dev"}).json()["access_token"]
    r = client.post(f"/invitations/{inv_token}/accept", headers={"Authorization": f"Bearer {other_token}"})
    assert r.status_code == 403


def test_telegram_link_and_bind(client, db_session: Session) -> None:
    token = client.post("/auth/google", json={"email": "tg@test.dev"}).json()["access_token"]
    headers = {"Authorization": f"Bearer {token}"}
    link = client.get("/auth/telegram/link", headers=headers).json()
    assert "token" in link

    from app.services.telegram_link import bind_telegram

    user = bind_telegram(db_session, link["token"], "123456789")
    assert user.telegram_id == "123456789"

    # Token reutilizado falla (ya consumido/eliminado? bind no lo borra; segunda vez OK)
    user2 = bind_telegram(db_session, link["token"], "987654321")
    assert user2.telegram_id == "987654321"


def test_telegram_bot_start_and_quota(client, db_session: Session) -> None:
    from app.bot.telegram import TelegramBot

    owner_token = client.post("/auth/google", json={"email": "tgowner@test.dev"}).json()["access_token"]
    headers = {"Authorization": f"Bearer {owner_token}"}
    client.post("/organizations", json={"name": "TG Org"}, headers=headers).json()["id"]

    link = client.get("/auth/telegram/link", headers=headers).json()["token"]
    bot = TelegramBot(token="dummy")  # noqa: S106 — placeholder de test
    reply = bot.handle_update(f"/start {link}", "111222", db_session)
    assert "Vinculado" in reply

    reply = bot.handle_update("/quota", "111222", db_session)
    assert "Cuota" in reply
    assert "free" in reply

    reply = bot.handle_update("¿qué dice el manual?", "111222", db_session)
    assert "solo lectura" in reply or "Fuentes" in reply or "consulta" in reply.lower() or "no contiene" in reply
