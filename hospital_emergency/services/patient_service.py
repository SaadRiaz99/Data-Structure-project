"""Application service coordinating the patient emergency workflow."""

from typing import Dict, List, Optional

from hospital_emergency.algorithms.searching import binary_search
from hospital_emergency.algorithms.sorting import quick_sort
from hospital_emergency.data_structures.linked_list import LinkedList
from hospital_emergency.data_structures.stack import Stack
from hospital_emergency.models.patient import Patient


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
        """Return the highest-priority patient without changing the queue."""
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

    def undo_last_registration(self) -> Optional[Patient]:
        """Undo the most recent registration and return the removed patient."""
        patient = self._undo_stack.pop()
        if patient is None:
            return None

        self._patients = self._without_patient(patient.patient_id)
        return patient

    def _sort_by_severity(self, patients: List[Patient]) -> List[Patient]:
        severities = quick_sort([patient.severity_level for patient in patients])
        buckets: Dict[int, List[Patient]] = {}
        for patient in patients:
            buckets.setdefault(patient.severity_level, []).append(patient)

        ordered: List[Patient] = []
        for severity in severities:
            ordered.append(buckets[severity].pop(0))
        return ordered

    def _without_patient(self, patient_id: int) -> LinkedList[Patient]:
        remaining: LinkedList[Patient] = LinkedList()
        for patient in self._patients:
            if patient.patient_id != patient_id:
                remaining.append(patient)
        return remaining
