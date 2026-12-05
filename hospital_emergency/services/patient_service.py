"""Application service coordinating the patient emergency workflow."""

from pathlib import Path
from typing import Dict, List, Optional, Union

from hospital_emergency.algorithms.searching import binary_search
from hospital_emergency.algorithms.sorting import quick_sort
from hospital_emergency.data_structures.linked_list import LinkedList
from hospital_emergency.data_structures.stack import Stack
from hospital_emergency.models.patient import Patient
from hospital_emergency.storage.file_handler import load_patients, save_patients


class PatientService:
    """Manage registration, priority ordering, lookup, and undo for patients."""

    def __init__(self) -> None:
        self._patients: LinkedList[Patient] = LinkedList()
        self._undo_stack: Stack[Patient] = Stack()

    def register(self, patient: Patient) -> None:
        """Register a patient with a unique ID and record it for undo."""
        if self.search_by_id(patient.patient_id) is not None:
            raise ValueError(f"Patient ID {patient.patient_id} is already registered")

        self._patients.append(patient)
        self._undo_stack.push(patient)

    def patients(self) -> List[Patient]:
        """Return all registered patients in registration order."""
        return list(self._patients)

    def waiting_queue(self) -> List[Patient]:
        """Return patients ordered by severity, with the most critical first."""
        return self._sort_by_severity(self.patients())

    def call_most_critical(self) -> Optional[Patient]:
        """Call and remove the highest-priority patient from the waiting queue."""
        queue = self.waiting_queue()
        if not queue:
            return None

        patient = queue[0]
        self._patients = self._without_patient(patient.patient_id)
        self._undo_stack = self._stack_without(patient.patient_id)
        return patient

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

    def undo_last_registration(self) -> Optional[Patient]:
        """Undo the most recent registration and return the removed patient."""
        patient = self._undo_stack.pop()
        if patient is None:
            return None

        self._patients = self._without_patient(patient.patient_id)
        return patient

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

        for patient in loaded:
            if self.search_by_id(patient.patient_id) is not None:
                raise ValueError(
                    f"Patient ID {patient.patient_id} is already registered"
                )

        for patient in loaded:
            self.register(patient)
        return loaded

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

    def _without_patient(self, patient_id: int) -> LinkedList[Patient]:
        remaining: LinkedList[Patient] = LinkedList()
        for patient in self._patients:
            if patient.patient_id != patient_id:
                remaining.append(patient)
        return remaining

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
