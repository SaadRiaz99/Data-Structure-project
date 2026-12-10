"""Application service coordinating the patient emergency workflow."""

from pathlib import Path
from typing import Dict, List, Optional, Union

from hospital_emergency.algorithms.searching import binary_search
from hospital_emergency.algorithms.sorting import quick_sort
from hospital_emergency.data_structures.linked_list import LinkedList
from hospital_emergency.data_structures.stack import Stack
from hospital_emergency.models.patient import SEVERITY_LABELS, Patient
from hospital_emergency.storage.file_handler import (
    load_patients,
    sample_data_path,
    save_patients,
)


class PatientService:
    """Manage registration, priority ordering, lookup, and undo for patients."""

    def __init__(self) -> None:
        self._patients: LinkedList[Patient] = LinkedList()
        self._undo_stack: Stack[Patient] = Stack()

    # ------------------------------------------------------------------ #
    # Registration and primary-key checks
    # ------------------------------------------------------------------ #
    def exists(self, patient_id: int) -> bool:
        """Return True if ``patient_id`` (the primary key) is already used."""
        return self.search_by_id(patient_id) is not None

    def register(self, patient: Patient) -> None:
        """Register a patient with a unique ID and record it for undo."""
        if self.exists(patient.patient_id):
            raise ValueError(f"Patient ID {patient.patient_id} is already registered")

        self._patients.append(patient)
        self._undo_stack.push(patient)

    def next_available_id(self) -> int:
        """Return the smallest unused positive patient ID."""
        used = set(patient.patient_id for patient in self._patients)
        candidate = 1
        while candidate in used:
            candidate += 1
        return candidate

    # ------------------------------------------------------------------ #
    # Queries
    # ------------------------------------------------------------------ #
    def patients(self) -> List[Patient]:
        """Return all registered patients in registration order."""
        return list(self._patients)

    def count(self) -> int:
        """Return the number of registered patients."""
        return len(self._patients)

    def waiting_queue(self) -> List[Patient]:
        """Return patients ordered by severity, with the most critical first."""
        return self._sort_by_severity(self.patients())

    def peek_most_critical(self) -> Optional[Patient]:
        """Return the next patient to be called without removing them."""
        queue = self.waiting_queue()
        return queue[0] if queue else None

    def search_by_id(self, patient_id: int) -> Optional[Patient]:
        """Find a patient by ID using sorted IDs and binary search."""
        patients = self.patients()
        if not patients:
            return None

        patients_by_id = {patient.patient_id: patient for patient in patients}
        sorted_ids = quick_sort(list(patients_by_id))
        index = binary_search(sorted_ids, patient_id)
        if index == -1:
            return None

        return patients_by_id[sorted_ids[index]]

    def search_by_name(self, text: str) -> List[Patient]:
        """Return patients whose name contains ``text`` (case-insensitive)."""
        needle = text.strip().lower()
        if not needle:
            return self.patients()
        return [p for p in self._patients if needle in p.name.lower()]

    def statistics(self) -> Dict[str, int]:
        """Return the total count and a count per severity label."""
        stats = {"total": self.count()}
        for label in SEVERITY_LABELS.values():
            stats[label.lower()] = 0
        for patient in self._patients:
            stats[patient.severity_label.lower()] += 1
        return stats

    # ------------------------------------------------------------------ #
    # Removal
    # ------------------------------------------------------------------ #
    def call_most_critical(self) -> Optional[Patient]:
        """Call and remove the highest-priority patient from the waiting queue."""
        patient = self.peek_most_critical()
        if patient is None:
            return None
        return self.remove_patient(patient.patient_id)

    def remove_patient(self, patient_id: int) -> Optional[Patient]:
        """Remove a patient by ID (e.g. discharged). Return it, or None."""
        removed = self._patients.remove_first(lambda p: p.patient_id == patient_id)
        if removed is not None:
            self._undo_stack = self._stack_without(patient_id)
        return removed

    def undo_last_registration(self) -> Optional[Patient]:
        """Undo the most recent registration and return the removed patient."""
        patient = self._undo_stack.pop()
        if patient is None:
            return None

        self._patients.remove_first(lambda p: p.patient_id == patient.patient_id)
        return patient

    def can_undo(self) -> bool:
        return not self._undo_stack.is_empty()

    def clear(self) -> None:
        """Remove every patient and the undo history."""
        self._patients.clear()
        self._undo_stack.clear()

    # ------------------------------------------------------------------ #
    # Persistence
    # ------------------------------------------------------------------ #
    def save_to_file(
        self,
        file_path: Union[str, Path],
        file_format: Optional[str] = None,
    ) -> Path:
        """Persist all current patients to a JSON or CSV file."""
        return save_patients(self.patients(), file_path, file_format=file_format)

    def load_from_file(
        self,
        file_path: Union[str, Path],
        file_format: Optional[str] = None,
        replace: bool = True,
    ) -> List[Patient]:
        """Load patients from a JSON or CSV file into the service."""
        loaded = load_patients(file_path, file_format=file_format)

        if replace:
            rebuilt: LinkedList[Patient] = LinkedList()
            for patient in loaded:
                rebuilt.append(patient)
            self._patients = rebuilt
            self._undo_stack = Stack()
            return loaded

        # Check every primary key first so a conflict leaves the service unchanged.
        for patient in loaded:
            if self.exists(patient.patient_id):
                raise ValueError(
                    f"Patient ID {patient.patient_id} is already registered"
                )

        for patient in loaded:
            self.register(patient)
        return loaded

    def load_sample_data(self, file_format: str = "csv") -> List[Patient]:
        """Replace current patients with the bundled sample records."""
        return self.load_from_file(sample_data_path(file_format))

    # ------------------------------------------------------------------ #
    # Helpers
    # ------------------------------------------------------------------ #
    def _sort_by_severity(self, patients: List[Patient]) -> List[Patient]:
        """Sort patients by severity (1 = most critical first)."""
        if not patients:
            return []

        sorted_levels = quick_sort([patient.severity_level for patient in patients])
        remaining = patients.copy()
        ordered: List[Patient] = []

        for level in sorted_levels:
            for index, patient in enumerate(remaining):
                if patient.severity_level == level:
                    ordered.append(remaining.pop(index))
                    break

        return ordered

    def _stack_without(self, patient_id: int) -> Stack[Patient]:
        kept: List[Patient] = []
        while not self._undo_stack.is_empty():
            patient = self._undo_stack.pop()
            if patient is not None and patient.patient_id != patient_id:
                kept.append(patient)

        rebuilt: Stack[Patient] = Stack()
        for patient in reversed(kept):
            rebuilt.push(patient)
        return rebuilt
