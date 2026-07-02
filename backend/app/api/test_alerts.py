"""API-level tests for the Alert CRUD endpoints, including ownership checks."""

from __future__ import annotations

import pytest
from httpx import AsyncClient


@pytest.mark.asyncio
async def test_create_and_get_alert(client: AsyncClient, auth_headers: dict[str, str]) -> None:
    create_response = await client.post(
        "/api/v1/alerts",
        headers=auth_headers,
        json={"asset_symbol": "BTC", "condition": "ABOVE", "target_value": "50000"},
    )
    assert create_response.status_code == 201
    alert = create_response.json()["data"]
    assert alert["asset_symbol"] == "BTC"
    assert alert["status"] == "ACTIVE"

    get_response = await client.get(f"/api/v1/alerts/{alert['id']}", headers=auth_headers)
    assert get_response.status_code == 200
    assert get_response.json()["data"]["id"] == alert["id"]


@pytest.mark.asyncio
async def test_create_alert_rejects_unsupported_symbol(
    client: AsyncClient, auth_headers: dict[str, str]
) -> None:
    response = await client.post(
        "/api/v1/alerts",
        headers=auth_headers,
        json={"asset_symbol": "NOTREAL", "condition": "ABOVE", "target_value": "1"},
    )
    assert response.status_code == 422


@pytest.mark.asyncio
async def test_create_alert_rejects_non_positive_target(
    client: AsyncClient, auth_headers: dict[str, str]
) -> None:
    response = await client.post(
        "/api/v1/alerts",
        headers=auth_headers,
        json={"asset_symbol": "BTC", "condition": "ABOVE", "target_value": "-5"},
    )
    assert response.status_code == 422


@pytest.mark.asyncio
async def test_list_alerts_is_paginated(client: AsyncClient, auth_headers: dict[str, str]) -> None:
    for _ in range(3):
        await client.post(
            "/api/v1/alerts",
            headers=auth_headers,
            json={"asset_symbol": "ETH", "condition": "BELOW", "target_value": "1000"},
        )

    response = await client.get(
        "/api/v1/alerts", headers=auth_headers, params={"page": 1, "page_size": 2}
    )
    assert response.status_code == 200
    body = response.json()
    assert len(body["data"]) == 2
    assert body["meta"]["total"] == 3
    assert body["meta"]["total_pages"] == 2


@pytest.mark.asyncio
async def test_user_cannot_access_another_users_alert(client: AsyncClient) -> None:
    owner_headers = await _register_and_login(client, "owner-alert@example.com")
    stranger_headers = await _register_and_login(client, "stranger-alert@example.com")

    create_response = await client.post(
        "/api/v1/alerts",
        headers=owner_headers,
        json={"asset_symbol": "BTC", "condition": "ABOVE", "target_value": "1"},
    )
    alert_id = create_response.json()["data"]["id"]

    response = await client.get(f"/api/v1/alerts/{alert_id}", headers=stranger_headers)
    assert response.status_code == 404


@pytest.mark.asyncio
async def test_create_alert_without_auth_returns_401(client: AsyncClient) -> None:
    response = await client.post(
        "/api/v1/alerts",
        json={"asset_symbol": "BTC", "condition": "ABOVE", "target_value": "1"},
    )
    assert response.status_code == 401


@pytest.mark.asyncio
async def test_cancel_alert_then_get_returns_404(
    client: AsyncClient, auth_headers: dict[str, str]
) -> None:
    create_response = await client.post(
        "/api/v1/alerts",
        headers=auth_headers,
        json={"asset_symbol": "SOL", "condition": "ABOVE", "target_value": "10"},
    )
    alert_id = create_response.json()["data"]["id"]

    delete_response = await client.delete(f"/api/v1/alerts/{alert_id}", headers=auth_headers)
    assert delete_response.status_code == 204

    get_response = await client.get(f"/api/v1/alerts/{alert_id}", headers=auth_headers)
    assert get_response.status_code == 404


@pytest.mark.asyncio
async def test_admin_endpoint_forbidden_for_regular_user(
    client: AsyncClient, auth_headers: dict[str, str]
) -> None:
    response = await client.get("/api/v1/admin/stats", headers=auth_headers)
    assert response.status_code == 403


async def _register_and_login(client: AsyncClient, email: str) -> dict[str, str]:
    password = "StrongPass1"
    await client.post("/api/v1/auth/register", json={"email": email, "password": password})
    login_response = await client.post(
        "/api/v1/auth/login", json={"email": email, "password": password}
    )
    token = login_response.json()["data"]["access_token"]
    return {"Authorization": f"Bearer {token}"}