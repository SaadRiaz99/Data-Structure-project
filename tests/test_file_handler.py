import json
import tempfile
import unittest
from pathlib import Path

from hospital_emergency.models.patient import Patient
from hospital_emergency.storage.file_handler import (
    load_from_csv,
    load_from_json,
    load_patients,
    save_patients,
    save_to_csv,
    save_to_json,
)


class FileHandlerTests(unittest.TestCase):
    def setUp(self) -> None:
        self.temp_dir = tempfile.TemporaryDirectory()
        self.base = Path(self.temp_dir.name)
        self.patients = [
            Patient(1, "Alice Smith", 30, 4),
            Patient(2, "Bob Jones", 55, 1),
        ]

    def tearDown(self) -> None:
        self.temp_dir.cleanup()

    def test_save_and_load_json(self) -> None:
        target = self.base / "nested" / "patients.json"
        saved_path = save_to_json(self.patients, target)

        self.assertEqual(saved_path, target)
        self.assertTrue(target.is_file())
        self.assertEqual(load_from_json(target), self.patients)

    def test_save_and_load_csv(self) -> None:
        target = self.base / "nested" / "patients.csv"
        saved_path = save_to_csv(self.patients, target)

        self.assertEqual(saved_path, target)
        self.assertTrue(target.is_file())
        self.assertEqual(load_from_csv(target), self.patients)

    def test_unified_save_and_load_infers_extension_and_supports_explicit_format(
        self,
    ) -> None:
        json_file = self.base / "data.json"
        csv_file = self.base / "data.csv"
        custom_file = self.base / "backup.dat"

        save_patients(self.patients, json_file)
        save_patients(self.patients, csv_file)
        save_patients(self.patients, custom_file, file_format="json")

        self.assertEqual(load_patients(json_file), self.patients)
        self.assertEqual(load_patients(csv_file), self.patients)
        self.assertEqual(load_patients(custom_file, file_format="JSON"), self.patients)

    def test_empty_patient_list_round_trip(self) -> None:
        json_file = self.base / "empty.json"
        csv_file = self.base / "empty.csv"

        save_to_json([], json_file)
        save_to_csv([], csv_file)

        self.assertEqual(load_from_json(json_file), [])
        self.assertEqual(load_from_csv(csv_file), [])

    def test_unsupported_format_raises_value_error(self) -> None:
        with self.assertRaises(ValueError):
            save_patients(self.patients, self.base / "patients.txt")

        with self.assertRaises(ValueError):
            load_patients(self.base / "patients.xml")

    def test_missing_file_raises_file_not_found(self) -> None:
        with self.assertRaises(FileNotFoundError):
            load_from_json(self.base / "missing.json")

        with self.assertRaises(FileNotFoundError):
            load_from_csv(self.base / "missing.csv")

    def test_invalid_json_content_raises_value_error(self) -> None:
        bad_json = self.base / "bad.json"
        bad_json.write_text("{not valid json", encoding="utf-8")
        with self.assertRaises(ValueError):
            load_from_json(bad_json)

        non_list = self.base / "dict.json"
        non_list.write_text(json.dumps({"patient_id": 1}), encoding="utf-8")
        with self.assertRaises(ValueError):
            load_from_json(non_list)

    def test_duplicate_ids_and_invalid_fields_raise_value_error(self) -> None:
        dup_json = self.base / "dup.json"
        dup_json.write_text(
            json.dumps(
                [
                    {"patient_id": 1, "name": "A", "age": 20, "severity_level": 1},
                    {"patient_id": 1, "name": "B", "age": 25, "severity_level": 2},
                ]
            ),
            encoding="utf-8",
        )
        with self.assertRaises(ValueError):
            load_from_json(dup_json)

        bool_json = self.base / "bool.json"
        bool_json.write_text(
            json.dumps(
                [{"patient_id": True, "name": "A", "age": 20, "severity_level": 1}]
            ),
            encoding="utf-8",
        )
        with self.assertRaises(ValueError):
            load_from_json(bool_json)

        bad_severity = self.base / "severity.json"
        bad_severity.write_text(
            json.dumps(
                [{"patient_id": 1, "name": "A", "age": 20, "severity_level": 5}]
            ),
            encoding="utf-8",
        )
        with self.assertRaises(ValueError):
            load_from_json(bad_severity)

    def test_invalid_csv_headers_or_extra_columns_raise_value_error(self) -> None:
        missing_header = self.base / "missing_header.csv"
        missing_header.write_text("patient_id,name,age\n1,Alice,30\n", encoding="utf-8")
        with self.assertRaises(ValueError):
            load_from_csv(missing_header)

        extra_col = self.base / "extra_col.csv"
        extra_col.write_text(
            "patient_id,name,age,severity_level\n1,Alice,30,2,extra\n",
            encoding="utf-8",
        )
        with self.assertRaises(ValueError):
            load_from_csv(extra_col)


if __name__ == "__main__":
    unittest.main()
