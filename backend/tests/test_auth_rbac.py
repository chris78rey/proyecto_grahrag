"""Tests de auth y RBAC multi-tenant (ADR-0001): 401 sin token, roles, aislamiento."""
from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from app.models import Organization, OrganizationMember, OrgRole, Subscription, SubscriptionStatus, User


def _seed(db: Session) -> tuple[int, int]:
    owner = User(email="owner@test.dev")
    member = User(email="member@test.dev")
    db.add_all([owner, member])
    db.flush()

    org = Organization(name="Tenant A")
    db.add(org)
    db.flush()
    db.add(Subscription(organization_id=org.id, plan="free", status=SubscriptionStatus.ACTIVE))
    db.add(OrganizationMember(organization_id=org.id, user_id=owner.id, role=OrgRole.OWNER))
    db.add(OrganizationMember(organization_id=org.id, user_id=member.id, role=OrgRole.MEMBER))
    db.commit()
    return owner.id, org.id


def test_health(client: TestClient) -> None:
    r = client.get("/health")
    assert r.status_code == 200
    assert r.json()["status"] == "ok"


def test_auth_me_requires_token(client: TestClient) -> None:
    r = client.get("/auth/me")
    assert r.status_code == 401


def test_google_login_creates_user_and_returns_token(client: TestClient, db_session: Session) -> None:
    r = client.post("/auth/google", json={"email": "nuevo@test.dev"})
    assert r.status_code == 200
    token = r.json()["access_token"]
    assert token

    me = client.get("/auth/me", headers={"Authorization": f"Bearer {token}"})
    assert me.status_code == 200
    assert me.json()["email"] == "nuevo@test.dev"


def test_create_organization_and_list_members(client: TestClient, db_session: Session) -> None:
    token = client.post("/auth/google", json={"email": "owner@test.dev"}).json()["access_token"]
    headers = {"Authorization": f"Bearer {token}"}

    org = client.post("/organizations", json={"name": "Tenant X"}, headers=headers)
    assert org.status_code == 201
    org_id = org.json()["id"]

    members = client.get(f"/organizations/{org_id}/members", headers=headers)
    assert members.status_code == 200
    roles = {m["user"]["email"]: m["role"] for m in members.json()}
    assert roles == {"owner@test.dev": "owner"}


def test_member_cannot_invite(client: TestClient, db_session: Session) -> None:
    owner_token = client.post("/auth/google", json={"email": "owner2@test.dev"}).json()["access_token"]
    org_id = client.post(
        "/organizations", json={"name": "Tenant Y"}, headers={"Authorization": f"Bearer {owner_token}"}
    ).json()["id"]

    member_token = client.post("/auth/google", json={"email": "member2@test.dev"}).json()["access_token"]
    r = client.post(
        f"/organizations/{org_id}/invitations",
        json={"email": "nuevo2@test.dev", "role": "member"},
        headers={"Authorization": f"Bearer {member_token}"},
    )
    assert r.status_code == 403  # member no puede invitar; solo owner/admin


def test_foreign_member_blocked(client: TestClient, db_session: Session) -> None:
    token = client.post("/auth/google", json={"email": "foraneo@test.dev"}).json()["access_token"]
    headers = {"Authorization": f"Bearer {token}"}

    r = client.get("/organizations/999/members", headers=headers)
    assert r.status_code in (403, 404)
