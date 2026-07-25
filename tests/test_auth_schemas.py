import pytest
from pydantic import ValidationError

from app.models.user import UserRole
from app.schemas.auth import UserLogin, UserRegister


def test_user_register_requires_email_or_phone():
    with pytest.raises(ValidationError):
        UserRegister(full_name="Ali Hassan", password="Secret123!")


def test_user_register_rejects_short_password():
    with pytest.raises(ValidationError):
        UserRegister(
            full_name="Ali Hassan",
            email="ali@example.com",
            password="short",
        )


def test_user_register_rejects_short_full_name():
    with pytest.raises(ValidationError):
        UserRegister(
            full_name="A",
            email="ali@example.com",
            password="Secret123!",
        )


def test_user_register_rejects_invalid_email():
    with pytest.raises(ValidationError):
        UserRegister(
            full_name="Ali Hassan",
            email="not-an-email",
            password="Secret123!",
        )


def test_user_register_rejects_short_phone():
    with pytest.raises(ValidationError):
        UserRegister(
            full_name="Ali Hassan",
            phone="123",
            password="Secret123!",
        )


def test_user_register_accepts_email_only():
    payload = UserRegister(
        full_name="Ali Hassan",
        email="ali@example.com",
        password="Secret123!",
    )
    assert payload.role == UserRole.CUSTOMER
    assert payload.phone is None


def test_user_login_requires_email_or_phone():
    with pytest.raises(ValidationError):
        UserLogin(password="Secret123!")
