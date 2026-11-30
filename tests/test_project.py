import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import api
import donnees
import produit


class FakeResponse:
    def __init__(self, payload=None, body=b"", headers=None, status_code=200):
        self._payload = payload if payload is not None else []
        self._body = body
        self.headers = headers or {}
        self.status_code = status_code
        self.is_redirect = False
        self.closed = False

    def raise_for_status(self):
        return None

    def json(self):
        return self._payload

    def iter_content(self, chunk_size=8192):
        yield self._body

    def close(self):
        self.closed = True


class ProjectTests(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.previous_history_file = donnees.HISTORY_FILE
        donnees.HISTORY_FILE = Path(self.temp_dir.name) / "historique.json"
        produit.app.config.update(TESTING=True)
        self.client = produit.app.test_client()

    def tearDown(self):
        donnees.HISTORY_FILE = self.previous_history_file
        self.temp_dir.cleanup()

    def test_health_check(self):
        response = self.client.get("/healthz")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.get_json(), {"status": "ok"})

    @patch("api.top_stations", return_value=[{"name": "Radio One"}])
    def test_top_route(self, top_stations):
        response = self.client.get("/api/top")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.get_json(), [{"name": "Radio One"}])
        top_stations.assert_called_once_with(24)

    @patch("api.chercher_stations", return_value=[{"stationuuid": "station-1"}])
    def test_search_route_saves_history(self, search_stations):
        response = self.client.get("/api/search?q=Jazz")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.get_json()), 1)
        self.assertEqual(donnees.charger_radios(), [{"recherche": "Jazz", "resultats": 1}])
        search_stations.assert_called_once_with("Jazz", 24)

    @patch("api.ouvrir_flux")
    def test_proxy_requires_station_id(self, open_stream):
        response = self.client.get("/api/proxy?url=http://example.com/stream")
        self.assertEqual(response.status_code, 400)
        open_stream.assert_not_called()

    @patch("api.ouvrir_flux", return_value=None)
    def test_proxy_returns_gateway_error_for_missing_stream(self, open_stream):
        response = self.client.get("/api/proxy?id=12345678-1234-1234-1234-123456789abc")
        self.assertEqual(response.status_code, 502)
        open_stream.assert_called_once_with("12345678-1234-1234-1234-123456789abc")

    def test_history_round_trip_and_invalid_json(self):
        entries = [{"recherche": "Tunis", "resultats": 3}]
        self.assertTrue(donnees.sauvegarder_radios(entries))
        self.assertEqual(donnees.charger_radios(), entries)
        donnees.HISTORY_FILE.write_text("{broken", encoding="utf-8")
        self.assertEqual(donnees.charger_radios(), [])

    @patch("api.requests.get")
    def test_station_search_uses_api_and_returns_results(self, get):
        get.return_value = FakeResponse(payload=[{"stationuuid": "station-1"}])
        result = api.chercher_stations("Jazz", 1)
        self.assertEqual(result, [{"stationuuid": "station-1"}])
        self.assertEqual(get.call_count, 1)
        self.assertEqual(get.call_args.kwargs["params"]["name"], "Jazz")

    def test_stream_resolver_rejects_invalid_station_ids(self):
        with patch("api._get_json") as get_json:
            self.assertIsNone(api.ouvrir_flux("not-a-uuid"))
            get_json.assert_not_called()

    def test_private_addresses_are_not_valid_proxy_targets(self):
        self.assertFalse(api._is_public_http_url("http://127.0.0.1/audio"))
        self.assertFalse(api._is_public_http_url("file:///etc/passwd"))


if __name__ == "__main__":
    unittest.main()
