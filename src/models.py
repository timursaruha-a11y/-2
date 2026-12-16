"""Domain model for aircraft returned by OpenSky."""
from dataclasses import dataclass
from typing import Optional


@dataclass
class Aeroplane:
    callsign: str
    origin_country: str
    velocity: Optional[float]
    baro_altitude: Optional[float]
    icao24: str = ""
    longitude: Optional[float] = None
    latitude: Optional[float] = None
    on_ground: bool = False
    last_contact: Optional[int] = None

    def __post_init__(self):
        self.callsign = self._clean_text(self.callsign, "Позывной", allow_empty=True)
        self.origin_country = self._clean_text(
            self.origin_country, "Страна регистрации", allow_empty=False
        )
        self.icao24 = self._clean_text(self.icao24, "ICAO24", allow_empty=True)
        self.velocity = self._number_or_none(self.velocity, "Скорость")
        self.baro_altitude = self._number_or_none(self.baro_altitude, "Высота")
        self.longitude = self._number_or_none(self.longitude, "Долгота")
        self.latitude = self._number_or_none(self.latitude, "Широта")
        if self.velocity is not None and self.velocity < 0:
            raise ValueError("Скорость не может быть отрицательной.")
        if self.baro_altitude is not None and self.baro_altitude < 0:
            raise ValueError("Высота не может быть отрицательной.")
        if self.latitude is not None and not -90 <= self.latitude <= 90:
            raise ValueError("Широта должна быть в диапазоне от -90 до 90.")
        if self.longitude is not None and not -180 <= self.longitude <= 180:
            raise ValueError("Долгота должна быть в диапазоне от -180 до 180.")
        self.on_ground = bool(self.on_ground)

    @staticmethod
    def _clean_text(value, label, allow_empty):
        if value is None:
            value = ""
        if not isinstance(value, str):
            raise TypeError(f"{label} должен быть строкой.")
        value = value.strip()
        if not allow_empty and not value:
            raise ValueError(f"{label} не должен быть пустым.")
        return value

    @staticmethod
    def _number_or_none(value, label):
        if value is None:
            return None
        try:
            number = float(value)
        except (TypeError, ValueError):
            raise TypeError(f"{label} должен быть числом или None.")
        if number != number or number in (float("inf"), float("-inf")):
            raise ValueError(f"{label} должен быть конечным числом.")
        return number

    def __lt__(self, other):
        if not isinstance(other, Aeroplane):
            return NotImplemented
        return (self.velocity if self.velocity is not None else -1) < (
            other.velocity if other.velocity is not None else -1
        )

    def __gt__(self, other):
        if not isinstance(other, Aeroplane):
            return NotImplemented
        return (self.velocity if self.velocity is not None else -1) > (
            other.velocity if other.velocity is not None else -1
        )

    def __eq__(self, other):
        if not isinstance(other, Aeroplane):
            return NotImplemented
        return self.icao24 == other.icao24 and self.callsign == other.callsign

    def __str__(self):
        speed = "нет данных" if self.velocity is None else f"{self.velocity:.1f} м/с"
        altitude = "нет данных" if self.baro_altitude is None else f"{self.baro_altitude:.1f} м"
        return (
            f"{self.callsign or 'Без позывного'} | {self.origin_country} | "
            f"скорость: {speed} | высота: {altitude}"
        )

    def to_dict(self):
        return {
            "callsign": self.callsign,
            "origin_country": self.origin_country,
            "velocity": self.velocity,
            "baro_altitude": self.baro_altitude,
            "icao24": self.icao24,
            "longitude": self.longitude,
            "latitude": self.latitude,
            "on_ground": self.on_ground,
            "last_contact": self.last_contact,
        }

    @classmethod
    def from_dict(cls, data):
        return cls(**data)

    @classmethod
    def from_opensky_state(cls, state):
        """Convert OpenSky state-vector array (standard field positions)."""
        if len(state) < 14:
            raise ValueError("Запись OpenSky содержит недостаточно полей.")
        return cls(
            icao24=state[0] or "",
            callsign=state[1] or "",
            origin_country=state[2] or "Неизвестно",
            last_contact=state[4],
            longitude=state[5],
            latitude=state[6],
            baro_altitude=state[7],
            on_ground=state[8],
            velocity=state[9],
        )

    @classmethod
    def cast_to_object_list(cls, states):
        result = []
        for state in states:
            try:
                result.append(cls.from_opensky_state(state))
            except (TypeError, ValueError, IndexError):
                # Skip malformed records without stopping the whole import.
                continue
        return result

    @property
    def altitude(self):
        return self.baro_altitude

    def is_higher_than(self, other):
        """Return True when this aircraft has a greater known altitude."""
        if not isinstance(other, Aeroplane):
            raise TypeError("Сравнивать можно только объекты Aeroplane.")
        if self.baro_altitude is None or other.baro_altitude is None:
            return False
        return self.baro_altitude > other.baro_altitude

    def is_faster_than(self, other):
        """Return True when this aircraft has a greater known speed."""
        if not isinstance(other, Aeroplane):
            raise TypeError("Сравнивать можно только объекты Aeroplane.")
        if self.velocity is None or other.velocity is None:
            return False
        return self.velocity > other.velocity

    def __le__(self, other):
        if not isinstance(other, Aeroplane):
            return NotImplemented
        return not self > other

    def __ge__(self, other):
        if not isinstance(other, Aeroplane):
            return NotImplemented
        return not self < other
