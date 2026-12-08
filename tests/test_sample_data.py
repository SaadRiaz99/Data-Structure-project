"""Tests for the bundled raw data files and primary-key (patient_id) rules."""

import tempfile
import unittest
from pathlib import Path

from hospital_emergency.models.patient import Patient
from hospital_emergency.services.patient_service import PatientService
from hospital_emergency.storage.file_handler import (
    load_from_csv,
    load_from_json,
    load_patients,
    sample_data_path,
)

FIXTURES = Path(__file__).parent / "fixtures"


class SampleDataTests(unittest.TestCase):
    def setUp(self) -> None:
        self.csv_patients = load_from_csv(sample_data_path("csv"))
        self.json_patients = load_from_json(sample_data_path("json"))

    def test_sample_files_exist(self) -> None:
        self.assertTrue(sample_data_path("csv").is_file())
        self.assertTrue(sample_data_path("json").is_file())

    def test_sample_files_load_thirty_patients(self) -> None:
        self.assertEqual(len(self.csv_patients), 30)
        self.assertEqual(len(self.json_patients), 30)

    def test_csv_and_json_samples_contain_identical_records(self) -> None:
        self.assertEqual(self.csv_patients, self.json_patients)

    def test_every_record_has_a_primary_key(self) -> None:
        for patient in self.csv_patients:
            self.assertIsInstance(patient.patient_id, int)
            self.assertGreaterEqual(patient.patient_id, 1)

    def test_primary_keys_are_unique(self) -> None:
        ids = [patient.patient_id for patient in self.csv_patients]
        self.assertEqual(len(ids), len(set(ids)))

    def test_fields_are_in_range(self) -> None:
        for patient in self.csv_patients:
            self.assertTrue(patient.name)
            self.assertTrue(0 <= patient.age <= 120)
            self.assertIn(patient.severity_level, (1, 2, 3, 4))

    def test_sample_covers_every_severity_level(self) -> None:
        levels = {patient.severity_level for patient in self.csv_patients}
        self.assertEqual(levels, {1, 2, 3, 4})

    def test_sample_data_path_rejects_unknown_format(self) -> None:
        with self.assertRaises(ValueError):
            sample_data_path("xml")


class PrimaryKeyFileTests(unittest.TestCase):
    def test_duplicate_primary_key_in_csv_is_rejected(self) -> None:
        with self.assertRaisesRegex(ValueError, "Duplicate patient_id 201"):
            load_patients(FIXTURES / "duplicate_primary_key.csv")

    def test_duplicate_primary_key_in_json_is_rejected(self) -> None:
        with self.assertRaisesRegex(ValueError, "Duplicate patient_id 301"):
            load_patients(FIXTURES / "duplicate_primary_key.json")

    def test_missing_primary_key_column_is_rejected(self) -> None:
        with self.assertRaisesRegex(ValueError, "missing header\\(s\\): patient_id"):
            load_patients(FIXTURES / "missing_primary_key.csv")

    def test_excel_csv_with_bom_and_blank_row_loads(self) -> None:
        patients = load_patients(FIXTURES / "excel_bom.csv")
        self.assertEqual(patients, [Patient(401, "Excel Patient", 40, 2)])

    def test_bom_json_loads(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "bom.json"
            path.write_bytes(
                b'\xef\xbb\xbf[{"patient_id": 5, "name": "A", "age": 1, "severity_level": 1}]'
            )
            self.assertEqual(load_patients(path), [Patient(5, "A", 1, 1)])


class PrimaryKeyServiceTests(unittest.TestCase):
    def setUp(self) -> None:
        self.service = PatientService()
        self.service.load_sample_data("csv")

    def test_load_sample_data_fills_service(self) -> None:
        self.assertEqual(self.service.count(), 30)
        self.assertFalse(self.service.can_undo())

    def test_load_sample_data_from_json(self) -> None:
        service = PatientService()
        service.load_sample_data("json")
        self.assertEqual(service.patients(), self.service.patients())

    def test_exists_reports_known_and_unknown_ids(self) -> None:
        self.assertTrue(self.service.exists(101))
        self.assertTrue(self.service.exists(130))
        self.assertFalse(self.service.exists(100))
        self.assertFalse(self.service.exists(999))

    def test_registering_existing_primary_key_is_rejected(self) -> None:
        with self.assertRaisesRegex(ValueError, "Patient ID 105 is already registered"):
            self.service.register(Patient(105, "Someone Else", 30, 2))
        self.assertEqual(self.service.count(), 30)
        self.assertEqual(self.service.search_by_id(105).name, "Zainab Ahmed")

    def test_merging_file_with_conflicting_key_changes_nothing(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "extra.csv"
            path.write_text(
                "patient_id,name,age,severity_level\n"
                "500,New Person,20,3\n"
                "101,Clash,20,3\n",
                encoding="utf-8",
            )
            with self.assertRaisesRegex(ValueError, "Patient ID 101"):
                self.service.load_from_file(path, replace=False)
        self.assertEqual(self.service.count(), 30)
        self.assertFalse(self.service.exists(500))

    def test_next_available_id_skips_used_keys(self) -> None:
        self.assertEqual(self.service.next_available_id(), 1)
        self.service.register(Patient(1, "One", 1, 1))
        self.service.register(Patient(2, "Two", 2, 2))
        self.assertEqual(self.service.next_available_id(), 3)

    def test_every_sample_id_found_by_binary_search(self) -> None:
        for patient in self.service.patients():
            self.assertEqual(self.service.search_by_id(patient.patient_id), patient)

    def test_sample_round_trip_preserves_keys(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            for ext in ("csv", "json"):
                path = Path(tmp) / f"out.{ext}"
                self.service.save_to_file(path)
                reloaded = PatientService()
                reloaded.load_from_file(path)
                self.assertEqual(reloaded.patients(), self.service.patients())


if __name__ == "__main__":
    unittest.main()
