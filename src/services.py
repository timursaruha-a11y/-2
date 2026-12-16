"""Application-level operations."""
from .models import Aeroplane


def get_top_by_altitude(aeroplanes, count):
    if count < 0:
        raise ValueError("Количество не может быть отрицательным.")
    known = [plane for plane in aeroplanes if plane.baro_altitude is not None]
    return sorted(known, key=lambda plane: plane.baro_altitude, reverse=True)[:count]


def filter_by_origin_country(aeroplanes, country):
    target = country.strip().casefold()
    return [plane for plane in aeroplanes if plane.origin_country.casefold() == target]


def sort_by_speed(aeroplanes, descending=True):
    return sorted(
        aeroplanes,
        key=lambda plane: plane.velocity if plane.velocity is not None else -1,
        reverse=descending,
    )


def save_all(storage, aeroplanes):
    for plane in aeroplanes:
        storage.add_aeroplane(plane)
