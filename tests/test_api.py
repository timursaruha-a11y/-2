import unittest
from unittest.mock import Mock
import requests

from src.api import BaseAPI, NominatimAPI, OpenSkyAPI, AeroplanesAPI


class TestAPIClients(unittest.TestCase):
    def test_base_api_is_abstract(self):
        with self.assertRaises(TypeError):
            BaseAPI()

    def test_nominatim_returns_bbox(self):
        session = Mock()
        response = Mock()
        response.json.return_value = [{"boundingbox": ["40", "44", "-3", "2"]}]
        session.get.return_value = response
        api = NominatimAPI(session=session)
        self.assertEqual(api.get_country_bbox("Spain"), (40.0, 44.0, -3.0, 2.0))
        response.raise_for_status.assert_called_once()

    def test_nominatim_empty_country(self):
        with self.assertRaises(ValueError):
            NominatimAPI(session=Mock()).get_data(" ")

    def test_nominatim_not_found(self):
        session = Mock()
        response = Mock()
        response.json.return_value = []
        session.get.return_value = response
        with self.assertRaises(ValueError):
            NominatimAPI(session=session).get_data("Atlantis")

    def test_nominatim_http_error_propagates(self):
        session = Mock()
        response = Mock()
        response.raise_for_status.side_effect = requests.HTTPError("bad response")
        session.get.return_value = response
        with self.assertRaises(requests.HTTPError):
            NominatimAPI(session=session).get_data("Spain")

    def test_opensky_validates_bbox(self):
        with self.assertRaises(ValueError):
            OpenSkyAPI(session=Mock()).get_data((1, 2, 3))

    def test_opensky_returns_states(self):
        session = Mock()
        response = Mock()
        response.json.return_value = {"states": [["x"]], "time": 123}
        session.get.return_value = response
        self.assertEqual(OpenSkyAPI(session=session).get_data((1, 2, 3, 4)), [["x"]])

    def test_opensky_missing_states_returns_empty_list(self):
        session = Mock()
        response = Mock()
        response.json.return_value = {"states": None}
        session.get.return_value = response
        self.assertEqual(OpenSkyAPI(session=session).get_data((1, 2, 3, 4)), [])

    def test_facade_uses_both_clients(self):
        nominatim = Mock()
        nominatim.get_country_bbox.return_value = (1, 2, 3, 4)
        opensky = Mock()
        opensky.get_aeroplanes.return_value = [["state"]]
        api = AeroplanesAPI(nominatim, opensky)
        self.assertEqual(api.get_aeroplanes("Spain"), [["state"]])
        opensky.get_aeroplanes.assert_called_once_with((1, 2, 3, 4))


if __name__ == "__main__":
    unittest.main()
