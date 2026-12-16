import io
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path
from unittest.mock import patch, Mock

from src import main


class TestConsoleApplication(unittest.TestCase):
    def run_menu(self, answers, api_result=None):
        temp = tempfile.TemporaryDirectory()
        storage = main.JSONSaver(Path(temp.name) / "planes.json")
        api = Mock()
        api.get_aeroplanes.return_value = api_result or []
        output = io.StringIO()
        patches = [
            patch.object(main, "JSONSaver", return_value=storage),
            patch.object(main, "AeroplanesAPI", return_value=api),
            patch("builtins.input", side_effect=answers),
            patch("src.api.NominatimAPI"),
            patch("src.api.OpenSkyAPI"),
            patch("src.main.getpass", return_value="secret"),
        ]
        for item in patches:
            item.start()
        try:
            with redirect_stdout(output):
                main.user_interaction()
        finally:
            for item in reversed(patches):
                item.stop()
            temp.cleanup()
        return output.getvalue(), api

    def test_exit_menu(self):
        output, _ = self.run_menu(["", "0"])
        self.assertIn("До свидания", output)

    def test_invalid_menu_option(self):
        output, _ = self.run_menu(["", "9", "0"])
        self.assertIn("Неизвестная команда", output)

    def test_read_and_filter_saved_aircraft(self):
        output, _ = self.run_menu(["", "2", "3", "Spain", "4", "0"])
        self.assertIn("Самолёты не найдены", output)

    def test_fetch_aircraft_and_save(self):
        state = [
            "abc123", "CALL1", "Spain", 0, 123, 10.0, 20.0, 5000.0,
            False, 180.0, 0, None, None, False, None, None, None
        ]
        output, api = self.run_menu(["", "1", "Spain", "0"], [state])
        self.assertIn("Получено и сохранено записей: 1", output)
        api.get_aeroplanes.assert_called_once_with("Spain")

    def test_bad_top_n_is_handled(self):
        output, _ = self.run_menu(["", "2", "-1", "0"])
        self.assertIn("Количество не может быть отрицательным", output)

    def test_blank_country_does_not_call_api(self):
        output, api = self.run_menu(["", "1", "", "0"])
        self.assertIn("Название страны обязательно", output)
        api.get_aeroplanes.assert_not_called()


if __name__ == "__main__":
    unittest.main()
