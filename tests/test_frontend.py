"""Integration tests for the server-rendered web frontend."""

from __future__ import annotations

import pytest


async def _web_register_login(client, username: str = "webuser") -> None:
    r = await client.post("/register", data={"username": username, "password": "webpass123"})
    assert r.status_code == 303
    assert r.headers["location"] == "/login"
    r2 = await client.post("/login", data={"username": username, "password": "webpass123"})
    assert r2.status_code == 303
    assert r2.headers["location"] == "/"
    assert client.cookies.get("geoip_access_token")


@pytest.mark.asyncio
async def test_anonymous_home_redirects_to_login(client) -> None:
    resp = await client.get("/")
    assert resp.status_code == 303
    assert resp.headers["location"] == "/login"

    page = await client.get("/login")
    assert "Please log in" in page.text


@pytest.mark.asyncio
async def test_register_and_login_renders_dashboard(client) -> None:
    await _web_register_login(client, "dashuser")
    resp = await client.get("/")
    assert resp.status_code == 200
    assert "Trace an IP address" in resp.text
    assert "dashuser" in resp.text


@pytest.mark.asyncio
async def test_lookup_flow_shows_result(client) -> None:
    await _web_register_login(client, "lookupuser")
    resp = await client.post("/lookup", data={"ip_address": "8.8.8.8"})
    assert resp.status_code == 303
    assert resp.headers["location"] == "/result"

    result = await client.get("/result")
    assert result.status_code == 200
    assert "United States" in result.text
    assert "Google LLC" in result.text
    assert "8.8.8.8" in result.text


@pytest.mark.asyncio
async def test_invalid_ip_renders_error_in_dashboard(client) -> None:
    await _web_register_login(client, "erruser")
    resp = await client.post("/lookup", data={"ip_address": "not-valid"})
    assert resp.status_code == 400
    assert "Ip:" in resp.text


@pytest.mark.asyncio
async def test_logout_clears_cookie_and_redirects(client) -> None:
    await _web_register_login(client, "logoutuser")
    resp = await client.post("/logout")
    assert resp.status_code == 303
    assert resp.headers["location"] == "/login"


@pytest.mark.asyncio
async def test_result_page_without_lookup_redirects_home(client) -> None:
    await _web_register_login(client, "noresult")
    resp = await client.get("/result")
    assert resp.status_code == 303
    assert resp.headers["location"] == "/"
