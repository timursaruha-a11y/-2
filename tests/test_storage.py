import tempfile
import unittest
from pathlib import Path
from src.models import Aeroplane
from src.storage import JSONSaver


class TestJSONSaver(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.storage = JSONSaver(Path(self.temp_dir.name) / "planes.json")
        self.plane = Aeroplane("CALL", "Spain", 150, 8000, "icao123")

    def tearDown(self):
        self.temp_dir.cleanup()

    def test_add_and_get(self):
        self.storage.add_aeroplane(self.plane)
        result = self.storage.get_aeroplanes()
        self.assertEqual(len(result), 1)
        self.assertEqual(result[0].callsign, "CALL")

    def test_filter(self):
        self.storage.add_aeroplane(self.plane)
        self.assertEqual(
            len(self.storage.get_aeroplanes({"origin_country": "Spain"})), 1
        )
        self.assertEqual(
            len(self.storage.get_aeroplanes({"origin_country": "France"})), 0
        )

    def test_delete(self):
        self.storage.add_aeroplane(self.plane)
        self.storage.delete_aeroplane(self.plane)
        self.assertEqual(self.storage.get_aeroplanes(), [])

    def test_rejects_non_aircraft(self):
        with self.assertRaises(TypeError):
            self.storage.add_aeroplane({"callsign": "wrong"})

    def test_invalid_json_raises_clear_error(self):
        self.storage.filename.write_text("{broken", encoding="utf-8")
        with self.assertRaises(ValueError):
            self.storage.get_aeroplanes()


if __name__ == "__main__":
    unittest.main()
