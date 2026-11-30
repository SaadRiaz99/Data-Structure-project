import unittest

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


if __name__ == "__main__":
    unittest.main()
