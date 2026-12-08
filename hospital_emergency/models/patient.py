"""Patient domain model."""

from dataclasses import dataclass
from typing import Any, Dict

SEVERITY_LABELS = {
    1: "Critical",
    2: "High",
    3: "Medium",
    4: "Low",
}

MIN_AGE = 0
MAX_AGE = 120
MIN_SEVERITY = 1
MAX_SEVERITY = 4


def _is_int(value: Any) -> bool:
    # bool is a subclass of int, but True/False are never valid field values.
    return isinstance(value, int) and not isinstance(value, bool)


@dataclass
class Patient:
    """An emergency patient. ``patient_id`` is the primary key."""

    patient_id: int
    name: str
    age: int
    severity_level: int

    def __post_init__(self) -> None:
        if not _is_int(self.patient_id) or self.patient_id < 1:
            raise ValueError("Patient ID must be a positive whole number.")
        if not isinstance(self.name, str) or not self.name.strip():
            raise ValueError("Patient name cannot be empty.")
        self.name = self.name.strip()
        if not _is_int(self.age) or not MIN_AGE <= self.age <= MAX_AGE:
            raise ValueError(f"Age must be between {MIN_AGE} and {MAX_AGE}.")
        if not _is_int(self.severity_level) or not (
            MIN_SEVERITY <= self.severity_level <= MAX_SEVERITY
        ):
            raise ValueError(
                f"Severity level must be between {MIN_SEVERITY} and {MAX_SEVERITY}."
            )

    @property
    def severity_label(self) -> str:
        """Human-readable name for the severity level."""
        return SEVERITY_LABELS[self.severity_level]

    def to_dict(self) -> Dict[str, Any]:
        """Return the patient as a plain dictionary."""
        return {
            "patient_id": self.patient_id,
            "name": self.name,
            "age": self.age,
            "severity_level": self.severity_level,
        }
