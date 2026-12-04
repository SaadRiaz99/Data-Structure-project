"""Validation helpers for the graphical patient form.

This module deliberately does not import Tkinter, so it can be unit tested on
headless systems where a display is not available.
"""

from typing import Optional, Tuple

from hospital_emergency.models.patient import Patient

SEVERITY_CHOICES: Tuple[Tuple[int, str], ...] = (
    (1, "Critical"),
    (2, "High"),
    (3, "Medium"),
    (4, "Low"),
)

_SEVERITY_BY_NAME = {label.lower(): value for value, label in SEVERITY_CHOICES}


def format_severity(level: int) -> str:
    """Return a display string such as ``'1 - Critical'``."""
    for value, label in SEVERITY_CHOICES:
        if value == level:
            return f"{value} - {label}"
    return f"{level} - Unknown"


def _parse_int(
    value: object,
    field_name: str,
    minimum: int,
    maximum: Optional[int] = None,
) -> int:
    """Convert a form value to an integer inside the allowed range."""
    text = str(value).strip()
    if not text:
        raise ValueError(f"{field_name} is required.")

    try:
        number = int(text)
    except ValueError as error:
        raise ValueError(f"{field_name} must be a whole number.") from error

    if number < minimum:
        raise ValueError(f"{field_name} must be at least {minimum}.")
    if maximum is not None and number > maximum:
        raise ValueError(f"{field_name} must be at most {maximum}.")
    return number


def parse_severity(value: object) -> int:
    """Accept ``1``, ``'1'``, or ``'1 - Critical'`` and return the level."""
    if isinstance(value, int) and not isinstance(value, bool):
        number = value
    else:
        text = str(value).strip()
        if " - " in text:
            text = text.split(" - ", 1)[0].strip()

        if text.lower() in _SEVERITY_BY_NAME:
            return _SEVERITY_BY_NAME[text.lower()]

        try:
            number = int(text)
        except ValueError as error:
            raise ValueError("Severity must be a number from 1 to 4.") from error

    if number < 1 or number > 4:
        raise ValueError("Severity must be between 1 and 4.")
    return number


def parse_patient(
    patient_id: object,
    name: object,
    age: object,
    severity: object,
) -> Patient:
    """Validate raw form values and build a :class:`Patient`."""
    patient_id_value = _parse_int(patient_id, "Patient ID", minimum=1)

    name_value = str(name).strip()
    if not name_value:
        raise ValueError("Patient name cannot be empty.")

    age_value = _parse_int(age, "Age", minimum=0, maximum=120)
    severity_value = parse_severity(severity)

    return Patient(patient_id_value, name_value, age_value, severity_value)
