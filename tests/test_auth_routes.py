from app.core.security import create_access_token, hash_password
from app.models.user import User, UserRole


AUTH_PREFIX = "/api/v1/auth"


def _register(client, **overrides):
    payload = {
        "full_name": "Ali Hassan",
        "email": "ali@example.com",
        "password": "Secret123!",
        "role": "customer",
    }
    payload.update(overrides)
    return client.post(f"{AUTH_PREFIX}/register", json=payload)


def _login(client, **overrides):
    payload = {
        "email": "ali@example.com",
        "password": "Secret123!",
    }
    payload.update(overrides)
    return client.post(f"{AUTH_PREFIX}/login", json=payload)


# --- Register ---


def test_register_success_with_email(client):
    response = _register(client)
    assert response.status_code == 201
    body = response.json()
    assert body["email"] == "ali@example.com"
    assert body["role"] == "customer"
    assert body["is_active"] is True
    assert "hashed_password" not in body
    assert "password" not in body


def test_register_success_with_phone_only(client):
    response = _register(
        client,
        email=None,
        phone="+252612345678",
    )
    assert response.status_code == 201
    assert response.json()["phone"] == "+252612345678"
    assert response.json()["email"] is None


def test_register_success_shop_owner_role(client):
    response = _register(
        client,
        email="owner@example.com",
        role="shop_owner",
    )
    assert response.status_code == 201
    assert response.json()["role"] == "shop_owner"


def test_register_success_barber_role(client):
    response = _register(
        client,
        email="barber@example.com",
        role="barber",
    )
    assert response.status_code == 201
    assert response.json()["role"] == "barber"


def test_register_rejects_admin_self_signup(client):
    response = _register(client, role="admin")
    assert response.status_code == 403
    assert "admin" in response.json()["detail"].lower()


def test_register_rejects_duplicate_email(client):
    assert _register(client).status_code == 201
    response = _register(client, phone="+252600000001")
    assert response.status_code == 400
    assert "email" in response.json()["detail"].lower()


def test_register_rejects_duplicate_phone(client):
    assert _register(client, email=None, phone="+252612345678").status_code == 201
    response = _register(
        client,
        email="other@example.com",
        phone="+252612345678",
    )
    assert response.status_code == 400
    assert "phone" in response.json()["detail"].lower()


def test_register_validation_missing_contact(client):
    response = client.post(
        f"{AUTH_PREFIX}/register",
        json={
            "full_name": "Ali Hassan",
            "password": "Secret123!",
        },
    )
    assert response.status_code == 422


def test_register_validation_short_password(client):
    response = _register(client, password="short")
    assert response.status_code == 422


def test_register_validation_invalid_email(client):
    response = _register(client, email="bad-email")
    assert response.status_code == 422


# --- Login ---


def test_login_success_with_email(client):
    _register(client)
    response = _login(client)
    assert response.status_code == 200
    body = response.json()
    assert "access_token" in body
    assert "refresh_token" in body
    assert body["token_type"] == "bearer"


def test_login_success_with_phone(client):
    _register(client, email=None, phone="+252612345678")
    response = _login(
        client,
        email=None,
        phone="+252612345678",
        password="Secret123!",
    )
    # UserLogin may need email omitted properly
    response = client.post(
        f"{AUTH_PREFIX}/login",
        json={"phone": "+252612345678", "password": "Secret123!"},
    )
    assert response.status_code == 200


def test_login_rejects_wrong_password(client):
    _register(client)
    response = _login(client, password="WrongPass1")
    assert response.status_code == 401
    assert response.json()["detail"] == "Invalid credentials"


def test_login_rejects_unknown_user(client):
    response = _login(client, email="missing@example.com")
    assert response.status_code == 401
    assert response.json()["detail"] == "Invalid credentials"


def test_login_rejects_inactive_user(client, db_session):
    user = User(
        full_name="Inactive User",
        email="inactive@example.com",
        hashed_password=hash_password("Secret123!"),
        role=UserRole.CUSTOMER,
        is_active=False,
    )
    db_session.add(user)
    db_session.commit()

    response = client.post(
        f"{AUTH_PREFIX}/login",
        json={"email": "inactive@example.com", "password": "Secret123!"},
    )
    assert response.status_code == 403
    assert "inactive" in response.json()["detail"].lower()


def test_login_validation_missing_contact(client):
    response = client.post(
        f"{AUTH_PREFIX}/login",
        json={"password": "Secret123!"},
    )
    assert response.status_code == 422


# --- Refresh ---


def test_refresh_success(client):
    _register(client)
    login_body = _login(client).json()
    response = client.post(
        f"{AUTH_PREFIX}/refresh",
        json={"refresh_token": login_body["refresh_token"]},
    )
    assert response.status_code == 200
    body = response.json()
    assert body["access_token"]
    assert body["refresh_token"]
    assert body["token_type"] == "bearer"


def test_refresh_rejects_access_token(client):
    _register(client)
    access_token = _login(client).json()["access_token"]
    response = client.post(
        f"{AUTH_PREFIX}/refresh",
        json={"refresh_token": access_token},
    )
    assert response.status_code == 401
    assert "type" in response.json()["detail"].lower()


def test_refresh_rejects_invalid_token(client):
    response = client.post(
        f"{AUTH_PREFIX}/refresh",
        json={"refresh_token": "not.a.jwt"},
    )
    assert response.status_code == 401


def test_refresh_validation_missing_token(client):
    response = client.post(f"{AUTH_PREFIX}/refresh", json={})
    assert response.status_code == 422


# --- /me ---


def test_me_success(client):
    _register(client)
    access_token = _login(client).json()["access_token"]
    response = client.get(
        f"{AUTH_PREFIX}/me",
        headers={"Authorization": f"Bearer {access_token}"},
    )
    assert response.status_code == 200
    body = response.json()
    assert body["email"] == "ali@example.com"
    assert "hashed_password" not in body


def test_me_rejects_missing_token(client):
    response = client.get(f"{AUTH_PREFIX}/me")
    assert response.status_code in (401, 403)


def test_me_rejects_invalid_token(client):
    response = client.get(
        f"{AUTH_PREFIX}/me",
        headers={"Authorization": "Bearer not.a.jwt"},
    )
    assert response.status_code == 401


def test_me_rejects_refresh_token_as_access(client):
    _register(client)
    refresh_token = _login(client).json()["refresh_token"]
    response = client.get(
        f"{AUTH_PREFIX}/me",
        headers={"Authorization": f"Bearer {refresh_token}"},
    )
    assert response.status_code == 401
    assert "type" in response.json()["detail"].lower()


def test_me_rejects_token_for_missing_user(client):
    token = create_access_token(999999)
    response = client.get(
        f"{AUTH_PREFIX}/me",
        headers={"Authorization": f"Bearer {token}"},
    )
    assert response.status_code == 401


def test_me_rejects_inactive_user_token(client, db_session):
    user = User(
        full_name="Inactive User",
        email="inactive2@example.com",
        hashed_password=hash_password("Secret123!"),
        role=UserRole.CUSTOMER,
        is_active=True,
    )
    db_session.add(user)
    db_session.commit()
    db_session.refresh(user)

    token = create_access_token(user.id)
    user.is_active = False
    db_session.commit()

    response = client.get(
        f"{AUTH_PREFIX}/me",
        headers={"Authorization": f"Bearer {token}"},
    )
    assert response.status_code == 401
