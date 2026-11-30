"""Helpers for the Radio Browser API and safe station-stream proxying."""

from __future__ import annotations

import ipaddress
import re
import socket
from urllib.parse import quote, urljoin, urlsplit

import requests

BASE_URL = "https://de1.api.radio-browser.info/json"
HEADERS = {"User-Agent": "RadioMap/1.0 (radio station browser)"}
TIMEOUT = (5, 15)
MAX_LIMIT = 100
_UUID_RE = re.compile(r"^[0-9a-fA-F-]{36}$")


def _limit(value: int) -> int:
    """Clamp API result limits to a safe, useful range."""
    try:
        return max(1, min(int(value), MAX_LIMIT))
    except (TypeError, ValueError):
        return 20


def _get_json(path: str, params: dict | None = None) -> list:
    """Fetch a Radio Browser JSON endpoint, returning an empty list on failure."""
    try:
        response = requests.get(
            f"{BASE_URL}/{path.lstrip('/')}",
            params=params,
            headers=HEADERS,
            timeout=TIMEOUT,
        )
        response.raise_for_status()
        payload = response.json()
        return payload if isinstance(payload, list) else []
    except (requests.RequestException, ValueError):
        return []


def _station_params(limit: int) -> dict:
    return {
        "limit": _limit(limit),
        "order": "clickcount",
        "reverse": "true",
        "hidebroken": "true",
    }


def chercher_stations(terme: str, limite: int = 20) -> list:
    """Search stations by name, tag/genre, country, or state/city."""
    terme = (terme or "").strip()
    if not terme:
        return []

    results = []
    seen = set()
    for field in ("name", "tag", "country", "state"):
        params = _station_params(limite)
        params[field] = terme
        for station in _get_json("stations/search", params):
            station_id = station.get("stationuuid") or station.get("url_resolved") or station.get("url")
            if station_id and station_id not in seen:
                seen.add(station_id)
                results.append(station)
                if len(results) >= _limit(limite):
                    return results
    return results


def stations_par_pays(pays: str, limite: int = 20) -> list:
    """Return stations in a country."""
    pays = (pays or "").strip()
    if not pays:
        return []
    country_path = quote(pays, safe="")
    return _get_json(f"stations/bycountry/{country_path}", _station_params(limite))


def top_stations(limite: int = 20) -> list:
    """Return the most-clicked stations."""
    return _get_json(f"stations/topclick/{_limit(limite)}")


def liste_pays() -> list:
    """Return countries that have stations, sorted by country name."""
    countries = _get_json("countries")
    return sorted(countries, key=lambda country: str(country.get("name", "")).casefold())


def _is_public_http_url(url: str) -> bool:
    """Reject non-HTTP URLs and hosts resolving to private or special-use IPs."""
    try:
        parsed = urlsplit(url)
        if parsed.scheme not in {"http", "https"} or not parsed.hostname:
            return False
        if parsed.username or parsed.password:
            return False
        host = parsed.hostname
        try:
            addresses = {ipaddress.ip_address(host)}
        except ValueError:
            answers = socket.getaddrinfo(host, parsed.port or (443 if parsed.scheme == "https" else 80))
            addresses = {ipaddress.ip_address(answer[4][0]) for answer in answers}
        return bool(addresses) and all(address.is_global for address in addresses)
    except (OSError, ValueError, TypeError):
        return False


def _open_public_stream(url: str):
    """Open a public station URL, validating every redirect to avoid SSRF."""
    current_url = url
    for _ in range(5):
        if not _is_public_http_url(current_url):
            return None
        try:
            response = requests.get(
                current_url,
                headers=HEADERS,
                timeout=TIMEOUT,
                stream=True,
                allow_redirects=False,
            )
        except requests.RequestException:
            return None

        if response.is_redirect:
            location = response.headers.get("Location")
            response.close()
            if not location:
                return None
            current_url = urljoin(current_url, location)
            continue
        if response.status_code >= 400:
            response.close()
            return None
        return response
    return None


def ouvrir_flux(station_id: str):
    """Resolve a known station UUID through Radio Browser and open its stream."""
    station_id = (station_id or "").strip()
    if not _UUID_RE.fullmatch(station_id):
        return None
    stations = _get_json(f"stations/byuuid/{quote(station_id, safe='')}")
    if not stations:
        return None
    stream_url = stations[0].get("url_resolved") or stations[0].get("url")
    return _open_public_stream(stream_url) if stream_url else None
