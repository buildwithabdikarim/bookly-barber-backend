from jose import JWTError
import pytest

from app.core.security import (
    create_access_token,
    create_refresh_token,
    decode_token,
    hash_password,
    verify_password,
)


def test_hash_password_is_not_plaintext():
    hashed = hash_password("Secret123!")
    assert hashed != "Secret123!"
    assert hashed.startswith("$2")


def test_verify_password_success_and_failure():
    hashed = hash_password("Secret123!")
    assert verify_password("Secret123!", hashed) is True
    assert verify_password("wrong-password", hashed) is False


def test_access_token_contains_expected_claims():
    token = create_access_token(42)
    payload = decode_token(token)
    assert payload["sub"] == "42"
    assert payload["type"] == "access"
    assert "exp" in payload


def test_refresh_token_contains_expected_claims():
    token = create_refresh_token(42)
    payload = decode_token(token)
    assert payload["sub"] == "42"
    assert payload["type"] == "refresh"
    assert "exp" in payload


def test_decode_token_rejects_invalid_token():
    with pytest.raises(JWTError):
        decode_token("not-a-valid-jwt")
