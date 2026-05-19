"""Unit tests for the geolocation service normalisation logic."""

from __future__ import annotations

import httpx
import pytest

from app.core.exceptions import ProviderError
from app.services.geolocation import GeolocationService


def _make_service(handler) -> GeolocationService:
    transport = httpx.MockTransport(handler)
    client = httpx.AsyncClient(base_url="https://ipwho.is", transport=transport)
    return GeolocationService(client)


@pytest.mark.asyncio
async def test_successful_lookup_normalises_fields() -> None:
    def handler(req: httpx.Request) -> httpx.Response:
        assert req.url.path == "/8.8.4.4"
        return httpx.Response(200, json={
            "success": True,
            "ip": "8.8.4.4",
            "country": "United States",
            "region": "California",
            "city": "Mountain View",
            "latitude": 37.4056,
            "longitude": -122.0775,
            "timezone": {"id": "America/Los_Angeles"},
            "connection": {"isp": "Google LLC"},
        })

    svc = _make_service(handler)
    async with svc._client:
        result = await svc.lookup("8.8.4.4")

    assert result.ip_address == "8.8.4.4"
    assert result.country == "United States"
    assert result.timezone == "America/Los_Angeles"
    assert result.isp == "Google LLC"
    assert result.latitude == 37.4056


@pytest.mark.asyncio
async def test_missing_required_fields_raises_provider_error() -> None:
    def handler(_: httpx.Request) -> httpx.Response:
        return httpx.Response(200, json={"success": True, "country": "X"})

    svc = _make_service(handler)
    async with svc._client:
        with pytest.raises(ProviderError):
            await svc.lookup("1.2.3.4")


@pytest.mark.asyncio
async def test_provider_success_false_raises_provider_error() -> None:
    def handler(_: httpx.Request) -> httpx.Response:
        return httpx.Response(200, json={"success": False, "message": "Invalid IP"})

    svc = _make_service(handler)
    async with svc._client:
        with pytest.raises(ProviderError, match="Invalid IP"):
            await svc.lookup("999.999.999.999")


@pytest.mark.asyncio
async def test_server_error_raises_provider_unavailable() -> None:
    from app.core.exceptions import ProviderUnavailableError

    def handler(_: httpx.Request) -> httpx.Response:
        return httpx.Response(503)

    svc = _make_service(handler)
    async with svc._client:
        with pytest.raises(ProviderUnavailableError):
            await svc.lookup("1.1.1.1")
