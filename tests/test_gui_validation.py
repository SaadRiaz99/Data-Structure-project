import unittest

from hospital_emergency.gui_validation import (
    format_severity,
    parse_patient,
    parse_severity,
)


class GuiValidationTests(unittest.TestCase):
    def test_parse_patient_returns_patient(self) -> None:
        patient = parse_patient("7", "  Sara Ahmed  ", "45", "1 - Critical")

        self.assertEqual(patient.patient_id, 7)
        self.assertEqual(patient.name, "Sara Ahmed")
        self.assertEqual(patient.age, 45)
        self.assertEqual(patient.severity_level, 1)

    def test_patient_id_must_be_a_number(self) -> None:
        with self.assertRaisesRegex(ValueError, "Patient ID must be a whole number"):
            parse_patient("abc", "Ali", "30", "2")

    def test_patient_id_must_be_positive(self) -> None:
        with self.assertRaisesRegex(ValueError, "Patient ID must be at least 1"):
            parse_patient("0", "Ali", "30", "2")

    def test_name_cannot_be_empty(self) -> None:
        with self.assertRaisesRegex(ValueError, "name cannot be empty"):
            parse_patient("1", "   ", "30", "2")

    def test_age_must_be_in_range(self) -> None:
        with self.assertRaisesRegex(ValueError, "Age must be at least 0"):
            parse_patient("1", "Ali", "-1", "2")
        with self.assertRaisesRegex(ValueError, "Age must be at most 120"):
            parse_patient("1", "Ali", "121", "2")

    def test_severity_accepts_number_text_and_label(self) -> None:
        self.assertEqual(parse_severity(1), 1)
        self.assertEqual(parse_severity("2"), 2)
        self.assertEqual(parse_severity("3 - Medium"), 3)
        self.assertEqual(parse_severity("Low"), 4)

    def test_severity_must_be_in_range(self) -> None:
        with self.assertRaisesRegex(ValueError, "Severity must"):
            parse_severity("5")
        with self.assertRaisesRegex(ValueError, "Severity must"):
            parse_severity("urgent")

    def test_format_severity(self) -> None:
        self.assertEqual(format_severity(1), "1 - Critical")
        self.assertEqual(format_severity(4), "4 - Low")
        self.assertEqual(format_severity(9), "9 - Unknown")


if __name__ == "__main__":
    unittest.main()
