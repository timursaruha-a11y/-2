"""API clients for Nominatim and OpenSky."""
from abc import ABC, abstractmethod
import requests


class BaseAPI(ABC):
    """Common interface for external API clients."""

    @abstractmethod
    def get_data(self, *args, **kwargs):
        """Fetch data from an external service."""
        raise NotImplementedError


class NominatimAPI(BaseAPI):
    """Resolve a country name to a bounding box using OpenStreetMap Nominatim."""

    URL = "https://nominatim.openstreetmap.org/search"

    def __init__(self, timeout=20, session=None):
        self.timeout = timeout
        self.session = session or requests.Session()
        self.session.headers.update({
            "User-Agent": "AeroplaneTracker/1.0 (educational project)"
        })

    def get_data(self, country):
        if not isinstance(country, str) or not country.strip():
            raise ValueError("Название страны не должно быть пустым.")
        response = self.session.get(
            self.URL,
            params={"country": country.strip(), "format": "jsonv2", "limit": 1},
            timeout=self.timeout,
        )
        response.raise_for_status()
        results = response.json()
        if not results:
            raise ValueError(f"Страна не найдена: {country}")
        bbox = results[0].get("boundingbox")
        if not bbox or len(bbox) != 4:
            raise ValueError("Сервис не вернул корректный boundingbox.")
        # Nominatim order: south, north, west, east.
        south, north, west, east = map(float, bbox)
        return south, north, west, east

    def get_country_bbox(self, country):
        return self.get_data(country)


class OpenSkyAPI(BaseAPI):
    """Retrieve aircraft states inside a geographic bounding box."""

    URL = "https://opensky-network.org/api/states/all"

    def __init__(self, timeout=30, username=None, password=None, session=None):
        self.timeout = timeout
        self.session = session or requests.Session()
        self.auth = (username, password) if username and password else None

    def get_data(self, bbox):
        if len(bbox) != 4:
            raise ValueError("Bounding box должен содержать 4 координаты.")
        south, north, west, east = map(float, bbox)
        if not (-90 <= south <= north <= 90 and -180 <= west <= east <= 180):
            raise ValueError("Некорректные географические координаты.")
        params = {
            "lamin": south, "lamax": north,
            "lomin": west, "lomax": east,
        }
        response = self.session.get(
            self.URL, params=params, timeout=self.timeout, auth=self.auth
        )
        response.raise_for_status()
        payload = response.json()
        if not isinstance(payload, dict):
            raise ValueError("Неожиданный формат ответа OpenSky.")
        return payload.get("states") or []

    def get_aeroplanes(self, bbox):
        return self.get_data(bbox)


class AeroplanesAPI:
    """Facade combining country lookup and aircraft retrieval."""

    def __init__(self, nominatim=None, opensky=None):
        self.nominatim = nominatim or NominatimAPI()
        self.opensky = opensky or OpenSkyAPI()

    def get_aeroplanes(self, country):
        bbox = self.nominatim.get_country_bbox(country)
        return self.opensky.get_aeroplanes(bbox)
