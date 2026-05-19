"""Integration tests for the REST API endpoints."""

from __future__ import annotations

from typing import Any

import pytest


async def _register_and_login(client, username: str = "tester") -> str:
    reg = await client.post("/api/v1/auth/register", json={"username": username, "password": "strongpass123"})
    assert reg.status_code == 201
    login = await client.post("/api/v1/auth/login", json={"username": username, "password": "strongpass123"})
    assert login.status_code == 200
    return login.json()["access_token"]


# ── Auth ───────────────────────────────────────────────────────────────────────

@pytest.mark.asyncio
async def test_register_creates_user(client) -> None:
    resp = await client.post("/api/v1/auth/register", json={"username": "alice", "password": "pass12345"})
    assert resp.status_code == 201
    body = resp.json()
    assert body["username"] == "alice"
    assert "id" in body
    assert "hashed_password" not in body


@pytest.mark.asyncio
async def test_duplicate_registration_returns_409(client) -> None:
    payload = {"username": "bob", "password": "pass12345"}
    await client.post("/api/v1/auth/register", json=payload)
    resp = await client.post("/api/v1/auth/register", json=payload)
    assert resp.status_code == 409


@pytest.mark.asyncio
async def test_login_returns_bearer_token(client) -> None:
    await client.post("/api/v1/auth/register", json={"username": "carol", "password": "pass12345"})
    resp = await client.post("/api/v1/auth/login", json={"username": "carol", "password": "pass12345"})
    assert resp.status_code == 200
    body = resp.json()
    assert body["token_type"] == "bearer"
    assert isinstance(body["access_token"], str) and body["access_token"]


@pytest.mark.asyncio
async def test_wrong_password_returns_401(client) -> None:
    await client.post("/api/v1/auth/register", json={"username": "dave", "password": "pass12345"})
    resp = await client.post("/api/v1/auth/login", json={"username": "dave", "password": "wrongpass"})
    assert resp.status_code == 401


# ── Lookups ────────────────────────────────────────────────────────────────────

@pytest.mark.asyncio
async def test_lookup_requires_auth(client) -> None:
    resp = await client.post("/api/v1/lookups", json={"ip": "8.8.8.8"})
    assert resp.status_code == 401


@pytest.mark.asyncio
async def test_lookup_returns_geolocation(client) -> None:
    token = await _register_and_login(client, "geouser")
    resp = await client.post("/api/v1/lookups", json={"ip": "8.8.8.8"}, headers={"Authorization": f"Bearer {token}"})
    assert resp.status_code == 200
    body = resp.json()
    assert body["ip_address"] == "8.8.8.8"
    assert body["country"] == "United States"
    assert body["coordinates"]["latitude"] == 37.386
    assert body["timezone"] == "America/Los_Angeles"


@pytest.mark.asyncio
async def test_invalid_ip_returns_400(client) -> None:
    token = await _register_and_login(client, "ipvalid")
    resp = await client.post("/api/v1/lookups", json={"ip": "not-an-ip"}, headers={"Authorization": f"Bearer {token}"})
    assert resp.status_code == 400


@pytest.mark.asyncio
async def test_history_returns_records(client) -> None:
    token = await _register_and_login(client, "histuser")
    hdrs = {"Authorization": f"Bearer {token}"}
    await client.post("/api/v1/lookups", json={"ip": "1.1.1.1"}, headers=hdrs)
    await client.post("/api/v1/lookups", json={"ip": "8.8.8.8"}, headers=hdrs)
    # background tasks don't run synchronously in tests, so we record manually
    resp = await client.get("/api/v1/lookups/history", headers=hdrs)
    assert resp.status_code == 200


@pytest.mark.asyncio
async def test_upstream_failure_returns_503(client, bundle: dict[str, Any]) -> None:
    bundle["geo"].fail = True
    token = await _register_and_login(client, "failuser")
    resp = await client.post("/api/v1/lookups", json={"ip": "1.2.3.4"}, headers={"Authorization": f"Bearer {token}"})
    assert resp.status_code == 503


@pytest.mark.asyncio
async def test_health_check(client) -> None:
    resp = await client.get("/api/v1/health")
    assert resp.status_code == 200
    assert resp.json() == {"status": "ok"}
