import io
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from hospital_emergency.main import main


class MainMenuTests(unittest.TestCase):
    def run_cli(self, inputs: list[str]) -> str:
        output = io.StringIO()
        with patch("builtins.input", side_effect=inputs), patch("sys.stdout", output):
            main()
        return output.getvalue()

    def test_full_workflow(self) -> None:
        output = self.run_cli(
            [
                "1", "1", "Low", "30", "4",
                "1", "2", "Critical", "50", "1",
                "2",
                "4",
                "6", "2",
                "3",
                "5",
                "9",
            ]
        )

        self.assertIn("Registered Low (ID 1).", output)
        self.assertIn("Registered Critical (ID 2).", output)
        self.assertIn("All Registered Patients", output)
        self.assertIn("Waiting Queue (Priority Order)", output)
        self.assertIn("Search Result", output)
        self.assertIn("Calling Critical (ID 2) with Critical priority.", output)
        self.assertIn("Undid registration of Low (ID 1).", output)
        self.assertIn("Goodbye!", output)

    def test_invalid_menu_input_then_exit(self) -> None:
        output = self.run_cli(["abc", "12", "9"])

        self.assertIn("Please enter a valid whole number.", output)
        self.assertIn("Value must be at most 9.", output)
        self.assertIn("Goodbye!", output)

    def test_duplicate_registration_is_reported(self) -> None:
        output = self.run_cli(
            [
                "1", "1", "Low", "30", "4",
                "1", "1", "Duplicate", "25", "2",
                "9",
            ]
        )

        self.assertIn("Registration failed: Patient ID 1 is already registered", output)

    def test_save_and_load_json_and_csv_via_menu(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            json_path = str(Path(tmp) / "patients.json")
            csv_path = str(Path(tmp) / "patients.csv")

            save_output = self.run_cli(
                [
                    "1", "1", "Alice", "30", "3",
                    "1", "2", "Bob", "45", "1",
                    "7", json_path,
                    "7", csv_path,
                    "9",
                ]
            )
            self.assertIn(f"Saved 2 patient(s) to {json_path}.", save_output)
            self.assertIn(f"Saved 2 patient(s) to {csv_path}.", save_output)

            load_json_output = self.run_cli(
                [
                    "8", json_path,
                    "2",
                    "9",
                ]
            )
            self.assertIn(f"Loaded 2 patient(s) from {json_path}.", load_json_output)
            self.assertIn("Alice", load_json_output)
            self.assertIn("Bob", load_json_output)

            load_csv_output = self.run_cli(
                [
                    "8", csv_path,
                    "4",
                    "9",
                ]
            )
            self.assertIn(f"Loaded 2 patient(s) from {csv_path}.", load_csv_output)
            self.assertIn("Waiting Queue (Priority Order)", load_csv_output)

    def test_save_and_load_errors_are_reported(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            missing_json = str(Path(tmp) / "does_not_exist.json")
            bad_ext = str(Path(tmp) / "patients.txt")

            output = self.run_cli(
                [
                    "7", bad_ext,
                    "8", missing_json,
                    "9",
                ]
            )

            self.assertIn("Save failed:", output)
            self.assertIn("Load failed:", output)


if __name__ == "__main__":
    unittest.main()
