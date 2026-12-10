"""Tests for the Tkinter GUI. Skipped automatically when no display is available."""

import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from hospital_emergency.models.patient import Patient
from hospital_emergency.services.patient_service import PatientService

try:
    import tkinter as tk

    from hospital_emergency.gui import blend

    HAS_TK = True
except ImportError:  # Python built without Tk
    HAS_TK = False

try:
    _root = tk.Tk()
    _root.destroy()
    HAS_DISPLAY = True
except Exception:  # no Tk or no display (e.g. headless CI)
    HAS_DISPLAY = False


@unittest.skipUnless(HAS_TK, "tkinter not installed")
class BlendTests(unittest.TestCase):
    def test_blend_endpoints_and_midpoint(self) -> None:
        self.assertEqual(blend("#000000", "#ffffff", 0), "#000000")
        self.assertEqual(blend("#000000", "#ffffff", 1), "#ffffff")
        self.assertEqual(blend("#000000", "#ffffff", 0.5), "#808080")
        self.assertEqual(blend("#000000", "#ffffff", 2), "#ffffff")


@unittest.skipUnless(HAS_DISPLAY, "Tk display not available")
class HospitalAppTests(unittest.TestCase):
    def setUp(self) -> None:
        from hospital_emergency.gui import HospitalApp

        self.root = tk.Tk()
        self.root.withdraw()
        self.service = PatientService()
        self.app = HospitalApp(self.root, self.service, animate=False)
        self.root.update_idletasks()

    def tearDown(self) -> None:
        self.app.close()

    def fill(self, patient_id: str, name: str, age: str, severity: int = 2) -> None:
        self.app.id_entry.set(patient_id)
        self.app.name_entry.set(name)
        self.app.age_entry.set(age)
        self.app.set_severity(severity)

    def table_ids(self):
        return [int(iid) for iid in self.app.tree.get_children()]

    def test_register_from_form(self) -> None:
        self.fill("7", "Alice", "30", 1)
        patient = self.app.register_from_form()
        self.assertEqual(patient, Patient(7, "Alice", 30, 1))
        self.assertEqual(self.table_ids(), [7])
        self.assertEqual(self.app.stat_cards["total"].value, 1)
        self.assertEqual(self.app.stat_cards["critical"].value, 1)
        self.assertEqual(self.app.id_entry.value(), "")  # form cleared
        self.assertIn("Registered Alice", self.app.last_message)

    def test_live_primary_key_check(self) -> None:
        self.service.register(Patient(5, "Existing", 40, 3))
        self.app.refresh()
        self.app.id_entry.set("5")
        self.assertIn("already exists", self.app.id_status.cget("text"))
        self.app.id_entry.set("6")
        self.assertIn("is available", self.app.id_status.cget("text"))
        self.app.id_entry.set("abc")
        self.assertIn("positive whole number", self.app.id_status.cget("text"))

    def test_duplicate_primary_key_is_blocked(self) -> None:
        self.service.register(Patient(5, "Existing", 40, 3))
        self.app.refresh()
        self.fill("5", "Imposter", "22")
        self.assertIsNone(self.app.register_from_form())
        self.assertIn("already registered", self.app.form_error.cget("text"))
        self.assertEqual(self.service.count(), 1)

    def test_invalid_form_values_are_reported(self) -> None:
        cases = [
            (("", "A", "3"), "ID is required"),
            (("0", "A", "3"), "positive whole number"),
            (("1", "", "3"), "name cannot be empty"),
            (("1", "A", "x"), "Age must be"),
            (("1", "A", "130"), "Age must be"),
        ]
        for values, message in cases:
            with self.subTest(values=values):
                self.fill(*values)
                self.assertIsNone(self.app.register_from_form())
                self.assertIn(message, self.app.form_error.cget("text"))
        self.assertEqual(self.service.count(), 0)

    def test_fill_next_id(self) -> None:
        self.service.register(Patient(1, "One", 1, 1))
        self.app.fill_next_id()
        self.assertEqual(self.app.id_entry.value(), "2")

    def test_call_next_and_undo(self) -> None:
        self.service.register(Patient(1, "Low", 30, 4))
        self.service.register(Patient(2, "Crit", 30, 1))
        self.app.refresh()
        self.assertEqual(self.app.next_name.cget("text"), "Crit")
        self.assertEqual(self.app.call_next().patient_id, 2)
        self.assertEqual(self.table_ids(), [1])
        self.assertEqual(self.app.undo().patient_id, 1)
        self.assertEqual(self.table_ids(), [])
        self.assertIsNone(self.app.call_next())
        self.assertIsNone(self.app.undo())
        self.assertEqual(self.app.next_name.cget("text"), "Queue is empty")
        self.assertFalse(self.app.call_button.enabled)
        self.assertFalse(self.app.undo_button.enabled)

    def test_views_and_search(self) -> None:
        self.service.register(Patient(3, "Low Lee", 30, 4))
        self.service.register(Patient(1, "Crit Cole", 30, 1))
        self.app.set_view("queue")
        self.assertEqual(self.table_ids(), [1, 3])
        self.app.set_view("all")
        self.assertEqual(self.table_ids(), [3, 1])
        self.app.search_entry.set("1")
        self.assertEqual(self.table_ids(), [1])
        self.app.search_entry.set("99")
        self.assertEqual(self.table_ids(), [])
        self.app.search_entry.set("lee")
        self.assertEqual(self.table_ids(), [3])

    def test_load_sample_and_clear(self) -> None:
        self.assertTrue(self.app.load_sample())
        self.assertEqual(len(self.table_ids()), 30)
        with patch("hospital_emergency.gui.messagebox.askyesno", return_value=True):
            self.assertTrue(self.app.clear_all())
        self.assertEqual(self.table_ids(), [])

    def test_remove_selected(self) -> None:
        self.service.register(Patient(1, "A", 30, 2))
        self.service.register(Patient(2, "B", 30, 3))
        self.app.refresh()
        self.app.tree.selection_set("2")
        with patch("hospital_emergency.gui.messagebox.askyesno", return_value=True):
            self.assertEqual(self.app.remove_selected().patient_id, 2)
        self.assertEqual(self.table_ids(), [1])

    def test_save_and_load_round_trip(self) -> None:
        self.app.load_sample()
        with tempfile.TemporaryDirectory() as tmp:
            for ext in ("csv", "json"):
                path = str(Path(tmp) / f"saved.{ext}")
                self.assertTrue(self.app.save_to(path))
                self.service.clear()
                self.assertTrue(self.app.load_from(path))
                self.assertEqual(self.service.count(), 30)

    def test_load_failure_shows_error(self) -> None:
        fixture = Path(__file__).parent / "fixtures" / "duplicate_primary_key.csv"
        self.assertFalse(self.app.load_from(str(fixture)))
        self.assertIn("Duplicate patient_id", self.app.last_message)
        self.assertFalse(self.app.load_from("missing-file.csv"))
        self.assertIn("Load failed", self.app.last_message)


if __name__ == "__main__":
    unittest.main()
