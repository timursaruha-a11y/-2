"""Storage abstractions and JSON implementation."""
from abc import ABC, abstractmethod
import json
from pathlib import Path
from .models import Aeroplane


class BaseStorage(ABC):
    @abstractmethod
    def add_aeroplane(self, aeroplane):
        raise NotImplementedError

    @abstractmethod
    def get_aeroplanes(self, criteria=None):
        raise NotImplementedError

    @abstractmethod
    def delete_aeroplane(self, aeroplane):
        raise NotImplementedError


class JSONSaver(BaseStorage):
    def __init__(self, filename="data/aeroplanes.json"):
        self.filename = Path(filename)
        self.filename.parent.mkdir(parents=True, exist_ok=True)
        if not self.filename.exists():
            self._write([])

    def _read(self):
        try:
            with self.filename.open("r", encoding="utf-8") as file:
                data = json.load(file)
            if not isinstance(data, list):
                raise ValueError("JSON-файл должен содержать список.")
            return data
        except json.JSONDecodeError as exc:
            raise ValueError(f"Повреждён JSON-файл: {exc}") from exc

    def _write(self, data):
        self.filename.parent.mkdir(parents=True, exist_ok=True)
        with self.filename.open("w", encoding="utf-8") as file:
            json.dump(data, file, ensure_ascii=False, indent=4)

    def add_aeroplane(self, aeroplane):
        if not isinstance(aeroplane, Aeroplane):
            raise TypeError("Можно сохранять только объекты Aeroplane.")
        data = self._read()
        record = aeroplane.to_dict()
        if record not in data:
            data.append(record)
            self._write(data)

    def get_aeroplanes(self, criteria=None):
        aircraft = [Aeroplane.from_dict(item) for item in self._read()]
        if not criteria:
            return aircraft
        return [
            plane for plane in aircraft
            if all(getattr(plane, key, None) == value for key, value in criteria.items())
        ]

    def delete_aeroplane(self, aeroplane):
        if not isinstance(aeroplane, Aeroplane):
            raise TypeError("Ожидается объект Aeroplane.")
        data = self._read()
        filtered = [
            item for item in data
            if not (
                item.get("icao24") == aeroplane.icao24
                and item.get("callsign") == aeroplane.callsign
            )
        ]
        self._write(filtered)

    def clear(self):
        self._write([])
