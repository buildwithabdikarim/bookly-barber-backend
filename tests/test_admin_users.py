from app.core.security import hash_password
from app.models.user import User, UserRole

AUTH = "/api/v1/auth"
ADMIN_USERS = "/api/v1/admin/users"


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
    db_session.refresh(user)
    return user, password


def _admin_token(client, db_session):
    admin, password = _make_admin(db_session)
    token = client.post(
        f"{AUTH}/login",
        json={"email": admin.email, "password": password},
    ).json()["access_token"]
    return admin, token


def _customer_token(client, email="customer@example.com"):
    client.post(
        f"{AUTH}/register",
        json={
            "full_name": "Customer User",
            "email": email,
            "password": "Secret123!",
            "role": "customer",
        },
    )
    return client.post(
        f"{AUTH}/login",
        json={"email": email, "password": "Secret123!"},
    ).json()["access_token"]


def test_admin_list_users_allows_admin(client, db_session):
    _, token = _admin_token(client, db_session)
    _customer_token(client)

    response = client.get(
        ADMIN_USERS,
        headers={"Authorization": f"Bearer {token}"},
    )
    assert response.status_code == 200
    body = response.json()
    assert body["total"] >= 2
    assert len(body["items"]) >= 2
    assert "hashed_password" not in body["items"][0]


def test_admin_list_users_forbids_customer(client):
    token = _customer_token(client)
    response = client.get(
        ADMIN_USERS,
        headers={"Authorization": f"Bearer {token}"},
    )
    assert response.status_code == 403


def test_admin_list_users_filter_by_role(client, db_session):
    _, token = _admin_token(client, db_session)
    _customer_token(client, email="c1@example.com")

    response = client.get(
        f"{ADMIN_USERS}?role=customer",
        headers={"Authorization": f"Bearer {token}"},
    )
    assert response.status_code == 200
    body = response.json()
    assert body["total"] >= 1
    assert all(item["role"] == "customer" for item in body["items"])


def test_admin_get_user_success(client, db_session):
    _, token = _admin_token(client, db_session)
    customer_token = _customer_token(client)
    me = client.get(
        f"{AUTH}/me",
        headers={"Authorization": f"Bearer {customer_token}"},
    ).json()

    response = client.get(
        f"{ADMIN_USERS}/{me['id']}",
        headers={"Authorization": f"Bearer {token}"},
    )
    assert response.status_code == 200
    assert response.json()["email"] == "customer@example.com"


def test_admin_get_user_not_found(client, db_session):
    _, token = _admin_token(client, db_session)
    response = client.get(
        f"{ADMIN_USERS}/999999",
        headers={"Authorization": f"Bearer {token}"},
    )
    assert response.status_code == 404


def test_admin_update_user_role_and_active(client, db_session):
    _, token = _admin_token(client, db_session)
    customer_token = _customer_token(client)
    me = client.get(
        f"{AUTH}/me",
        headers={"Authorization": f"Bearer {customer_token}"},
    ).json()

    response = client.patch(
        f"{ADMIN_USERS}/{me['id']}",
        headers={"Authorization": f"Bearer {token}"},
        json={"role": "shop_owner", "is_active": False, "full_name": "Promoted Owner"},
    )
    assert response.status_code == 200
    body = response.json()
    assert body["role"] == "shop_owner"
    assert body["is_active"] is False
    assert body["full_name"] == "Promoted Owner"


def test_admin_cannot_demote_self(client, db_session):
    admin, token = _admin_token(client, db_session)
    response = client.patch(
        f"{ADMIN_USERS}/{admin.id}",
        headers={"Authorization": f"Bearer {token}"},
        json={"role": "customer"},
    )
    assert response.status_code == 400
    assert "demote" in response.json()["detail"].lower()


def test_admin_cannot_deactivate_self(client, db_session):
    admin, token = _admin_token(client, db_session)
    response = client.patch(
        f"{ADMIN_USERS}/{admin.id}",
        headers={"Authorization": f"Bearer {token}"},
        json={"is_active": False},
    )
    assert response.status_code == 400
    assert "deactivate" in response.json()["detail"].lower()


def test_admin_update_forbids_customer(client, db_session):
    _make_admin(db_session)
    token = _customer_token(client)
    response = client.patch(
        f"{ADMIN_USERS}/1",
        headers={"Authorization": f"Bearer {token}"},
        json={"is_active": False},
    )
    assert response.status_code == 403
