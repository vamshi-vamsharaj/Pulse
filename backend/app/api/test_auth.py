"""API-level tests for the authentication endpoints."""

from __future__ import annotations

import pytest
from httpx import AsyncClient


@pytest.mark.asyncio
async def test_register_login_me_happy_path(client: AsyncClient) -> None:
    email = "flow-test@example.com"
    password = "StrongPass1"

    register_response = await client.post(
        "/api/v1/auth/register", json={"email": email, "password": password}
    )
    assert register_response.status_code == 201
    body = register_response.json()
    assert body["success"] is True
    assert body["data"]["email"] == email
    assert body["data"]["role"] == "user"

    login_response = await client.post(
        "/api/v1/auth/login", json={"email": email, "password": password}
    )
    assert login_response.status_code == 200
    token = login_response.json()["data"]["access_token"]
    assert token

    me_response = await client.get(
        "/api/v1/auth/me", headers={"Authorization": f"Bearer {token}"}
    )
    assert me_response.status_code == 200
    assert me_response.json()["data"]["email"] == email


@pytest.mark.asyncio
async def test_register_duplicate_email_returns_409(client: AsyncClient) -> None:
    payload = {"email": "dupe@example.com", "password": "StrongPass1"}
    first = await client.post("/api/v1/auth/register", json=payload)
    assert first.status_code == 201

    second = await client.post("/api/v1/auth/register", json=payload)
    assert second.status_code == 409
    assert second.json()["success"] is False


@pytest.mark.asyncio
async def test_login_wrong_password_returns_401(client: AsyncClient) -> None:
    payload = {"email": "wrongpass@example.com", "password": "StrongPass1"}
    await client.post("/api/v1/auth/register", json=payload)

    response = await client.post(
        "/api/v1/auth/login",
        json={"email": payload["email"], "password": "IncorrectPass1"},
    )
    assert response.status_code == 401


@pytest.mark.asyncio
async def test_login_unknown_email_returns_401_not_404(client: AsyncClient) -> None:
    response = await client.post(
        "/api/v1/auth/login",
        json={"email": "does-not-exist@example.com", "password": "StrongPass1"},
    )
    assert response.status_code == 401


@pytest.mark.asyncio
async def test_me_without_token_returns_401(client: AsyncClient) -> None:
    response = await client.get("/api/v1/auth/me")
    assert response.status_code == 401


@pytest.mark.asyncio
async def test_register_rejects_password_without_digit(client: AsyncClient) -> None:
    response = await client.post(
        "/api/v1/auth/register",
        json={"email": "nodigit@example.com", "password": "NoDigitsHere"},
    )
    assert response.status_code == 422


@pytest.mark.asyncio
async def test_register_rejects_unknown_field(client: AsyncClient) -> None:
    response = await client.post(
        "/api/v1/auth/register",
        json={"email": "extra@example.com", "password": "StrongPass1", "role": "admin"},
    )
    assert response.status_code == 422