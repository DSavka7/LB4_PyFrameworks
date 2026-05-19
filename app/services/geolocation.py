"""Upstream IP geolocation provider client."""

from __future__ import annotations

from typing import Any

import httpx

from app.core.exceptions import ProviderError, ProviderUnavailableError
from app.models import GeoLocation


class GeolocationService:
    """Fetch and normalise geolocation data from the ipwho.is provider."""

    def __init__(self, client: httpx.AsyncClient) -> None:
        self._client = client

    async def lookup(self, ip: str) -> GeoLocation:
        """Return normalised location for *ip*, or raise on failure."""
        raw = await self._fetch(ip)
        return self._parse(ip, raw)

    # ── Private ────────────────────────────────────────────────────────────────

    async def _fetch(self, ip: str) -> dict[str, Any]:
        try:
            response = await self._client.get(f"/{ip}")
            response.raise_for_status()
        except httpx.HTTPStatusError as exc:
            if exc.response.status_code >= 500:
                raise ProviderUnavailableError() from exc
            raise ProviderError("Provider rejected the request.") from exc
        except httpx.RequestError as exc:
            raise ProviderUnavailableError() from exc

        try:
            data = response.json()
        except ValueError as exc:
            raise ProviderError("Provider returned non-JSON body.") from exc

        if data.get("success") is False:
            msg = data.get("message") or "Provider could not process the IP address."
            raise ProviderError(str(msg))

        return data

    @staticmethod
    def _parse(ip: str, data: dict[str, Any]) -> GeoLocation:
        try:
            timezone = GeolocationService._extract_timezone(data.get("timezone"))
            isp = GeolocationService._extract_isp(data.get("connection"), data)

            return GeoLocation(
                ip_address=str(data.get("ip") or ip),
                country=str(data["country"]),
                region=str(data.get("region") or ""),
                city=str(data.get("city") or ""),
                latitude=float(data["latitude"]),
                longitude=float(data["longitude"]),
                timezone=timezone,
                isp=isp,
                raw_payload=data,
            )
        except (KeyError, TypeError, ValueError) as exc:
            raise ProviderError("Provider response is missing required fields.") from exc

    @staticmethod
    def _extract_timezone(tz: Any) -> str:
        if isinstance(tz, dict):
            value = tz.get("id") or tz.get("name")
            if value:
                return str(value)
        if isinstance(tz, str) and tz:
            return tz
        raise ProviderError("Provider did not return a valid timezone.")

    @staticmethod
    def _extract_isp(conn: Any, data: dict[str, Any]) -> str:
        if isinstance(conn, dict):
            value = conn.get("isp") or conn.get("org")
            if value:
                return str(value)
        fallback = data.get("org")
        if fallback:
            return str(fallback)
        raise ProviderError("Provider did not return ISP information.")
