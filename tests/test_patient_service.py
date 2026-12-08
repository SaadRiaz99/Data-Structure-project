import tempfile
import unittest
from pathlib import Path

from hospital_emergency.models.patient import Patient
from hospital_emergency.services.patient_service import PatientService


class PatientServiceTests(unittest.TestCase):
    def setUp(self) -> None:
        self.service = PatientService()
        self.critical = Patient(2, "Critical", 50, 1)
        self.high = Patient(3, "High", 40, 2)
        self.low = Patient(1, "Low", 30, 4)

    def test_registration_keeps_insertion_order(self) -> None:
        self.service.register(self.low)
        self.service.register(self.critical)

        self.assertEqual(self.service.patients(), [self.low, self.critical])

    def test_duplicate_patient_id_is_rejected(self) -> None:
        self.service.register(self.low)

        with self.assertRaises(ValueError):
            self.service.register(Patient(1, "Duplicate", 25, 3))

    def test_waiting_queue_orders_by_severity(self) -> None:
        self.service.register(self.low)
        self.service.register(self.critical)
        self.service.register(self.high)

        self.assertEqual(
            self.service.waiting_queue(),
            [self.critical, self.high, self.low],
        )

    def test_call_most_critical_removes_patient_from_queue(self) -> None:
        self.service.register(self.low)
        self.service.register(self.critical)

        self.assertEqual(self.service.call_most_critical(), self.critical)
        self.assertEqual(self.service.patients(), [self.low])
        self.assertIsNone(self.service.search_by_id(2))

    def test_undo_after_call_only_undoes_waiting_registration(self) -> None:
        self.service.register(self.low)
        self.service.register(self.critical)
        self.service.call_most_critical()

        self.assertEqual(self.service.undo_last_registration(), self.low)
        self.assertEqual(self.service.patients(), [])
        self.assertIsNone(self.service.undo_last_registration())

    def test_search_by_id(self) -> None:
        self.service.register(self.low)
        self.service.register(self.critical)

        self.assertEqual(self.service.search_by_id(2), self.critical)
        self.assertIsNone(self.service.search_by_id(99))

    def test_undo_last_registration(self) -> None:
        self.service.register(self.low)
        self.service.register(self.critical)

        self.assertEqual(self.service.undo_last_registration(), self.critical)
        self.assertEqual(self.service.patients(), [self.low])
        self.assertEqual(self.service.undo_last_registration(), self.low)
        self.assertEqual(self.service.patients(), [])
        self.assertIsNone(self.service.undo_last_registration())

    def test_save_and_load_json_and_csv(self) -> None:
        self.service.register(self.low)
        self.service.register(self.critical)

        with tempfile.TemporaryDirectory() as tmp:
            json_path = Path(tmp) / "patients.json"
            csv_path = Path(tmp) / "patients.csv"

            self.service.save_to_file(json_path)
            self.service.save_to_file(csv_path)

            restored_from_json = PatientService()
            restored_from_json.load_from_file(json_path)
            self.assertEqual(restored_from_json.patients(), [self.low, self.critical])
            self.assertEqual(
                restored_from_json.waiting_queue(),
                [self.critical, self.low],
            )
            self.assertIsNone(restored_from_json.undo_last_registration())

            restored_from_csv = PatientService()
            restored_from_csv.load_from_file(csv_path)
            self.assertEqual(restored_from_csv.patients(), [self.low, self.critical])
            self.assertEqual(restored_from_csv.search_by_id(2), self.critical)

    def test_load_merge_mode_is_atomic_on_duplicate_id(self) -> None:
        self.service.register(self.low)

        with tempfile.TemporaryDirectory() as tmp:
            csv_path = Path(tmp) / "incoming.csv"
            other = PatientService()
            other.register(self.high)
            other.register(Patient(1, "Conflict", 22, 2))
            other.save_to_file(csv_path)

            with self.assertRaises(ValueError):
                self.service.load_from_file(csv_path, replace=False)

            self.assertEqual(self.service.patients(), [self.low])

    def register_all(self) -> None:
        for patient in (self.low, self.critical, self.high):
            self.service.register(patient)

    def test_count_and_statistics(self) -> None:
        self.register_all()
        self.assertEqual(self.service.count(), 3)
        self.assertEqual(
            self.service.statistics(),
            {"total": 3, "critical": 1, "high": 1, "medium": 0, "low": 1},
        )

    def test_peek_does_not_remove(self) -> None:
        self.assertIsNone(self.service.peek_most_critical())
        self.register_all()
        self.assertEqual(self.service.peek_most_critical(), self.critical)
        self.assertEqual(self.service.count(), 3)

    def test_same_severity_is_first_come_first_served(self) -> None:
        first = Patient(10, "First", 30, 1)
        second = Patient(11, "Second", 30, 1)
        self.service.register(first)
        self.service.register(second)
        self.assertEqual(self.service.call_most_critical(), first)
        self.assertEqual(self.service.call_most_critical(), second)

    def test_remove_patient_also_drops_undo_entry(self) -> None:
        self.register_all()
        self.assertEqual(self.service.remove_patient(3), self.high)
        self.assertIsNone(self.service.remove_patient(3))
        # Undo now skips the discharged patient and undoes the one before it.
        self.assertEqual(self.service.undo_last_registration(), self.critical)
        self.assertEqual(self.service.patients(), [self.low])

    def test_search_by_name_is_case_insensitive(self) -> None:
        self.register_all()
        self.assertEqual(self.service.search_by_name("CRIT"), [self.critical])
        self.assertEqual(self.service.search_by_name("  "), self.service.patients())
        self.assertEqual(self.service.search_by_name("zzz"), [])

    def test_clear_and_can_undo(self) -> None:
        self.assertFalse(self.service.can_undo())
        self.register_all()
        self.assertTrue(self.service.can_undo())
        self.service.clear()
        self.assertEqual(self.service.count(), 0)
        self.assertFalse(self.service.can_undo())
        self.assertIsNone(self.service.undo_last_registration())

    def test_register_after_call_and_undo_keeps_list_consistent(self) -> None:
        self.register_all()
        self.service.call_most_critical()
        self.service.undo_last_registration()  # removes "High" (ID 3)
        self.service.register(Patient(4, "New", 20, 3))
        self.assertEqual(
            [p.patient_id for p in self.service.patients()], [1, 4]
        )


if __name__ == "__main__":
    unittest.main()
