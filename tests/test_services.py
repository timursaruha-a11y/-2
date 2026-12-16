import unittest
from unittest.mock import Mock
from src.models import Aeroplane
from src.services import (
    get_top_by_altitude, filter_by_origin_country, sort_by_speed, save_all
)


class TestServices(unittest.TestCase):
    def setUp(self):
        self.planes = [
            Aeroplane("A", "Spain", 100, 5000, "a"),
            Aeroplane("B", "France", 300, 12000, "b"),
            Aeroplane("C", "Spain", 200, 8000, "c"),
            Aeroplane("D", "Italy", None, None, "d"),
        ]

    def test_top_n_altitude_descending(self):
        result = get_top_by_altitude(self.planes, 2)
        self.assertEqual([p.callsign for p in result], ["B", "C"])

    def test_top_n_zero(self):
        self.assertEqual(get_top_by_altitude(self.planes, 0), [])

    def test_top_n_negative_raises(self):
        with self.assertRaises(ValueError):
            get_top_by_altitude(self.planes, -1)

    def test_filter_country_case_insensitive(self):
        self.assertEqual(
            [p.callsign for p in filter_by_origin_country(self.planes, "sPaIn")],
            ["A", "C"],
        )

    def test_filter_empty_result(self):
        self.assertEqual(filter_by_origin_country(self.planes, "Japan"), [])

    def test_sort_speed_descending_and_missing_last(self):
        result = sort_by_speed(self.planes)
        self.assertEqual([p.callsign for p in result], ["B", "C", "A", "D"])

    def test_sort_speed_ascending(self):
        result = sort_by_speed(self.planes, descending=False)
        self.assertEqual([p.callsign for p in result], ["D", "A", "C", "B"])

    def test_save_all_calls_storage(self):
        storage = Mock()
        save_all(storage, self.planes)
        self.assertEqual(storage.add_aeroplane.call_count, 4)


if __name__ == "__main__":
    unittest.main()
