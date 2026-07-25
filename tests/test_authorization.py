from app.core.security import hash_password
from app.models.user import User, UserRole

AUTH = "/api/v1/auth"
ADMIN_PING = "/api/v1/admin/ping"


def _register_and_login(client, email="user@example.com", password="Secret123!"):
    client.post(
        f"{AUTH}/register",
        json={
            "full_name": "Test User",
            "email": email,
            "password": password,
            "role": "customer",
        },
    )
    login = client.post(
        f"{AUTH}/login",
        json={"email": email, "password": password},
    )
    return login.json()["access_token"]


def _make_admin(db_session, email="admin@example.com", password="Secret123!"):
    user = User(
        full_name="Admin User",
        email=email,
        hashed_password=hash_password(password),
        role=UserRole.ADMIN,
        is_active=True,
    )
    db_session.add(user)
    db_session.commit()
    return email, password


def test_admin_ping_allows_admin(client, db_session):
    email, password = _make_admin(db_session)
    login = client.post(
        f"{AUTH}/login",
        json={"email": email, "password": password},
    )
    token = login.json()["access_token"]

    response = client.get(
        ADMIN_PING,
        headers={"Authorization": f"Bearer {token}"},
    )
    assert response.status_code == 200
    body = response.json()
    assert body["status"] == "ok"
    assert body["role"] == "admin"


def test_admin_ping_forbids_customer(client):
    token = _register_and_login(client)
    response = client.get(
        ADMIN_PING,
        headers={"Authorization": f"Bearer {token}"},
    )
    assert response.status_code == 403
    assert "permission" in response.json()["detail"].lower()


def test_admin_ping_forbids_shop_owner(client):
    client.post(
        f"{AUTH}/register",
        json={
            "full_name": "Owner",
            "email": "owner@example.com",
            "password": "Secret123!",
            "role": "shop_owner",
        },
    )
    token = client.post(
        f"{AUTH}/login",
        json={"email": "owner@example.com", "password": "Secret123!"},
    ).json()["access_token"]

    response = client.get(
        ADMIN_PING,
        headers={"Authorization": f"Bearer {token}"},
    )
    assert response.status_code == 403


def test_admin_ping_requires_auth(client):
    response = client.get(ADMIN_PING)
    assert response.status_code in (401, 403)
