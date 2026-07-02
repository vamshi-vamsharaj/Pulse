"""Unit tests for password hashing and JWT encode/decode."""

from __future__ import annotations

import time

import jwt
import pytest

from app.config import get_settings
from app.core.exceptions import AuthenticationException
from app.core.security import create_access_token, decode_access_token, hash_password, verify_password

_settings = get_settings()


def test_hash_password_produces_a_verifiable_hash() -> None:
    hashed = hash_password("StrongPass1")
    assert hashed != "StrongPass1"
    assert verify_password("StrongPass1", hashed) is True


def test_verify_password_rejects_wrong_password() -> None:
    hashed = hash_password("StrongPass1")
    assert verify_password("WrongPassword1", hashed) is False


def test_create_and_decode_access_token_round_trip() -> None:
    token = create_access_token(subject="user-123", extra_claims={"role": "user"})
    payload = decode_access_token(token)
    assert payload["sub"] == "user-123"
    assert payload["role"] == "user"
    assert payload["type"] == "access"
    assert "jti" in payload


def test_decode_access_token_rejects_expired_token() -> None:
    expired_payload = {
        "sub": "user-123",
        "iat": int(time.time()) - 10,
        "exp": int(time.time()) - 5,
        "jti": "test-jti",
        "type": "access",
    }
    expired_token = jwt.encode(
        expired_payload, _settings.JWT_SECRET_KEY, algorithm=_settings.JWT_ALGORITHM
    )
    with pytest.raises(AuthenticationException):
        decode_access_token(expired_token)


def test_decode_access_token_rejects_tampered_signature() -> None:
    token = create_access_token(subject="user-123")
    tampered = token[:-1] + ("A" if token[-1] != "A" else "B")
    with pytest.raises(AuthenticationException):
        decode_access_token(tampered)


def test_decode_access_token_rejects_wrong_token_type() -> None:
    non_access_payload = {
        "sub": "user-123",
        "iat": int(time.time()),
        "exp": int(time.time()) + 3600,
        "jti": "test-jti",
        "type": "refresh",
    }
    token = jwt.encode(
        non_access_payload, _settings.JWT_SECRET_KEY, algorithm=_settings.JWT_ALGORITHM
    )
    with pytest.raises(AuthenticationException):
        decode_access_token(token)