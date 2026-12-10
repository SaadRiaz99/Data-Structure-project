"""Read and write patient records in JSON and CSV files."""

import csv
import json
from pathlib import Path
from typing import Any, Dict, List, Optional, Union

from hospital_emergency.models.patient import Patient

CSV_COLUMNS = ["patient_id", "name", "age", "severity_level"]

DATA_DIR = Path(__file__).resolve().parent.parent / "data"


def sample_data_path(file_format: str = "csv") -> Path:
    """Return the path of the bundled sample patient file (json or csv)."""
    fmt = file_format.strip().lower()
    if fmt not in ("json", "csv"):
        raise ValueError(
            f"Unsupported file format '{fmt}'. Expected 'json' or 'csv'."
        )
    return DATA_DIR / f"sample_patients.{fmt}"


def _get_format(file_path: Path, file_format: Optional[str]) -> str:
    """Return 'json' or 'csv' from file_format or the file extension."""
    fmt = file_format if file_format is not None else file_path.suffix.lstrip(".")
    fmt = fmt.strip().lower()
    if fmt not in ("json", "csv"):
        raise ValueError(
            f"Unsupported file format '{fmt}'. Expected 'json' or 'csv'."
        )
    return fmt


def _read_int(
    value: Any,
    field_name: str,
    minimum: int,
    maximum: Optional[int] = None,
) -> int:
    """Convert a value to an int and check its allowed range."""
    # Reject booleans because bool is a subclass of int in Python.
    if isinstance(value, bool):
        raise ValueError(f"Field '{field_name}' must be an integer, not a boolean.")

    if isinstance(value, int):
        number = value
    elif isinstance(value, str) and value.strip():
        try:
            number = int(value.strip())
        except ValueError as error:
            raise ValueError(
                f"Field '{field_name}' must be a valid integer."
            ) from error
    else:
        raise ValueError(f"Field '{field_name}' must be an integer.")

    if number < minimum:
        raise ValueError(f"Field '{field_name}' must be at least {minimum}.")
    if maximum is not None and number > maximum:
        raise ValueError(f"Field '{field_name}' must be at most {maximum}.")
    return number


def _patient_to_dict(patient: Patient) -> Dict[str, Any]:
    """Turn a Patient object into a plain dictionary for saving."""
    return patient.to_dict()


def _dict_to_patient(row: Dict[str, Any]) -> Patient:
    """Validate a loaded dictionary and build a Patient object."""
    for field in CSV_COLUMNS:
        if field not in row:
            raise ValueError(f"Missing required patient field: '{field}'.")

    patient_id = _read_int(row["patient_id"], "patient_id", minimum=1)

    name = row["name"]
    if not isinstance(name, str) or not name.strip():
        raise ValueError("Field 'name' must be a non-empty string.")

    age = _read_int(row["age"], "age", minimum=0, maximum=120)
    severity = _read_int(
        row["severity_level"],
        "severity_level",
        minimum=1,
        maximum=4,
    )
    return Patient(patient_id, name.strip(), age, severity)


def _parse_patients(rows: List[Any]) -> List[Patient]:
    """Convert a list of raw records into unique Patient objects."""
    patients: List[Patient] = []
    seen_ids = set()

    for row in rows:
        if not isinstance(row, dict):
            raise ValueError("Each patient record must be an object/dictionary.")
        patient = _dict_to_patient(row)
        if patient.patient_id in seen_ids:
            raise ValueError(
                f"Duplicate patient_id {patient.patient_id} found in file."
            )
        seen_ids.add(patient.patient_id)
        patients.append(patient)

    return patients


def save_to_json(patients: List[Patient], file_path: Union[str, Path]) -> Path:
    """Save a list of patients to a JSON file."""
    path = Path(file_path)
    path.parent.mkdir(parents=True, exist_ok=True)
    data = [_patient_to_dict(patient) for patient in patients]

    with path.open("w", encoding="utf-8") as file:
        json.dump(data, file, indent=2)
    return path


def load_from_json(file_path: Union[str, Path]) -> List[Patient]:
    """Load and validate patients from a JSON file."""
    path = Path(file_path)
    with path.open("r", encoding="utf-8-sig") as file:
        try:
            data = json.load(file)
        except json.JSONDecodeError as error:
            raise ValueError(f"Invalid JSON in '{path}': {error}") from error

    if not isinstance(data, list):
        raise ValueError("JSON file must contain a list of patient objects.")
    return _parse_patients(data)


def save_to_csv(patients: List[Patient], file_path: Union[str, Path]) -> Path:
    """Save a list of patients to a CSV file."""
    path = Path(file_path)
    path.parent.mkdir(parents=True, exist_ok=True)

    with path.open("w", encoding="utf-8", newline="") as file:
        writer = csv.DictWriter(file, fieldnames=CSV_COLUMNS)
        writer.writeheader()
        for patient in patients:
            writer.writerow(_patient_to_dict(patient))
    return path


def load_from_csv(file_path: Union[str, Path]) -> List[Patient]:
    """Load and validate patients from a CSV file."""
    path = Path(file_path)
    with path.open("r", encoding="utf-8-sig", newline="") as file:
        reader = csv.DictReader(file)
        if reader.fieldnames is None:
            raise ValueError(f"CSV file '{path}' is empty or missing headers.")

        reader.fieldnames = [name.strip() for name in reader.fieldnames]
        missing = [col for col in CSV_COLUMNS if col not in reader.fieldnames]
        if missing:
            raise ValueError(
                f"CSV file '{path}' is missing header(s): {', '.join(missing)}."
            )

        rows: List[Dict[str, Any]] = []
        for row in reader:
            if None in row:
                raise ValueError(
                    f"CSV file '{path}' contains a row with extra columns."
                )
            # Skip rows that are completely blank, such as a trailing ",,,".
            if all(not (value or "").strip() for value in row.values()):
                continue
            rows.append(row)

    return _parse_patients(rows)


def save_patients(
    patients: List[Patient],
    file_path: Union[str, Path],
    file_format: Optional[str] = None,
) -> Path:
    """Save patients as JSON or CSV based on file_format or file extension."""
    path = Path(file_path)
    fmt = _get_format(path, file_format)
    handlers = {"json": save_to_json, "csv": save_to_csv}
    return handlers[fmt](patients, path)


def load_patients(
    file_path: Union[str, Path],
    file_format: Optional[str] = None,
) -> List[Patient]:
    """Load patients from JSON or CSV based on file_format or file extension."""
    path = Path(file_path)
    fmt = _get_format(path, file_format)
    handlers = {"json": load_from_json, "csv": load_from_csv}
    return handlers[fmt](path)
