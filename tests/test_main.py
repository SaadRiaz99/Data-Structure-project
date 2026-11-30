import io
import unittest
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
                "7",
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
        output = self.run_cli(["abc", "9", "7"])

        self.assertIn("Please enter a valid whole number.", output)
        self.assertIn("Value must be at most 7.", output)
        self.assertIn("Goodbye!", output)

    def test_duplicate_registration_is_reported(self) -> None:
        output = self.run_cli(
            [
                "1", "1", "Low", "30", "4",
                "1", "1", "Duplicate", "25", "2",
                "7",
            ]
        )

        self.assertIn("Registration failed: Patient ID 1 is already registered", output)


if __name__ == "__main__":
    unittest.main()
