import unittest
from src.models import Aeroplane


class TestAeroplane(unittest.TestCase):
    def setUp(self):
        self.first = Aeroplane("TEST1", "Spain", 200, 9000, "abc001")
        self.second = Aeroplane("TEST2", "France", 250, 11000, "abc002")

    def test_compare_speed(self):
        self.assertLess(self.first, self.second)
        self.assertGreater(self.second, self.first)

    def test_compare_altitude(self):
        self.assertTrue(self.second.is_higher_than(self.first))
        self.assertFalse(self.first.is_higher_than(self.second))

    def test_compare_speed_named_method(self):
        self.assertTrue(self.second.is_faster_than(self.first))
        self.assertFalse(self.first.is_faster_than(self.second))

    def test_compare_wrong_type(self):
        with self.assertRaises(TypeError):
            self.first.is_higher_than("not an aircraft")

    def test_invalid_latitude(self):
        with self.assertRaises(ValueError):
            Aeroplane("X", "Spain", 100, 1000, latitude=91)

    def test_invalid_speed_type(self):
        with self.assertRaises(TypeError):
            Aeroplane("X", "Spain", "fast", 1000)

    def test_negative_speed_is_invalid(self):
        with self.assertRaises(ValueError):
            Aeroplane("X", "Spain", -1, 1000)

    def test_empty_country_is_invalid(self):
        with self.assertRaises(ValueError):
            Aeroplane("X", "", 100, 1000)

    def test_to_dict_roundtrip(self):
        restored = Aeroplane.from_dict(self.first.to_dict())
        self.assertEqual(restored.callsign, self.first.callsign)
        self.assertEqual(restored.velocity, self.first.velocity)

    def test_opensky_conversion(self):
        state = ["abc123", "CALL1 ", "Spain", 0, 123, 10.0, 20.0, 5000.0,
                 False, 180.0, 0, None, None, False, None, None, None]
        plane = Aeroplane.from_opensky_state(state)
        self.assertEqual(plane.callsign, "CALL1")
        self.assertEqual(plane.origin_country, "Spain")
        self.assertEqual(plane.velocity, 180.0)


if __name__ == "__main__":
    unittest.main()
