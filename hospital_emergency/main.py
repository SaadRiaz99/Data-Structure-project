"""Command-line interface for the hospital emergency management system."""

from typing import List, Optional

from hospital_emergency.models.patient import Patient
from hospital_emergency.services.patient_service import PatientService

SEVERITY_LABELS = {
    1: "Critical",
    2: "High",
    3: "Medium",
    4: "Low",
}


def severity_label(level: int) -> str:
    """Return the human-readable name for a severity level."""
    return SEVERITY_LABELS.get(level, "Unknown")


def read_int(
    prompt: str,
    minimum: Optional[int] = None,
    maximum: Optional[int] = None,
) -> int:
    """Prompt until the user enters an integer inside the allowed range."""
    while True:
        try:
            value = int(input(prompt).strip())
        except ValueError:
            print("Please enter a valid whole number.")
            continue

        if minimum is not None and value < minimum:
            print(f"Value must be at least {minimum}.")
            continue
        if maximum is not None and value > maximum:
            print(f"Value must be at most {maximum}.")
            continue
        return value


def read_non_empty(prompt: str, error_message: str = "Input cannot be empty.") -> str:
    """Prompt until the user enters a non-empty string."""
    value = input(prompt).strip()
    while not value:
        print(error_message)
        value = input(prompt).strip()
    return value


def read_patient() -> Patient:
    """Collect details for a new patient from the user."""
    print("\n--- New Patient ---")
    patient_id = read_int("Patient ID: ", minimum=1)
    name = read_non_empty("Patient name: ", "Name cannot be empty.")
    age = read_int("Age: ", minimum=0, maximum=120)
    severity = read_int(
        "Severity level (1=Critical, 4=Low): ",
        minimum=1,
        maximum=4,
    )
    return Patient(patient_id, name, age, severity)


def print_patient_table(patients: List[Patient], title: str) -> None:
    """Display patients in a simple aligned table."""
    print(f"\n{title}")
    if not patients:
        print("  No patients to display.")
        return

    print(f"  {'ID':<8}{'Name':<22}{'Age':<6}{'Severity':<18}")
    print("  " + "-" * 54)
    for patient in patients:
        level = f"{patient.severity_level} ({severity_label(patient.severity_level)})"
        print(
            f"  {patient.patient_id:<8}"
            f"{patient.name:<22}"
            f"{patient.age:<6}"
            f"{level:<18}"
        )


def print_menu() -> None:
    """Print the available actions."""
    print("\n=== Hospital Emergency Management System ===")
    print("1. Register New Patient")
    print("2. Display All Patients")
    print("3. Call Most Critical Patient")
    print("4. Display Waiting Queue")
    print("5. Undo Last Registration")
    print("6. Search Patient by ID")
    print("7. Save Patients to File (JSON / CSV)")
    print("8. Load Patients from File (JSON / CSV)")
    print("9. Exit")


def handle_choice(service: PatientService, choice: int) -> bool:
    """Run one menu action. Return False when the user chooses to exit."""
    if choice == 1:
        patient = read_patient()
        try:
            service.register(patient)
        except ValueError as error:
            print(f"Registration failed: {error}")
        else:
            print(f"Registered {patient.name} (ID {patient.patient_id}).")

    elif choice == 2:
        print_patient_table(service.patients(), "All Registered Patients")

    elif choice == 3:
        patient = service.call_most_critical()
        if patient is None:
            print("No patients are waiting.")
        else:
            print(
                f"Calling {patient.name} (ID {patient.patient_id}) "
                f"with {severity_label(patient.severity_level)} priority."
            )

    elif choice == 4:
        print_patient_table(service.waiting_queue(), "Waiting Queue (Priority Order)")

    elif choice == 5:
        patient = service.undo_last_registration()
        if patient is None:
            print("Nothing to undo.")
        else:
            print(f"Undid registration of {patient.name} (ID {patient.patient_id}).")

    elif choice == 6:
        patient_id = read_int("Enter patient ID to search: ", minimum=1)
        patient = service.search_by_id(patient_id)
        if patient is None:
            print(f"No patient found with ID {patient_id}.")
        else:
            print_patient_table([patient], "Search Result")

    elif choice == 7:
        file_path = read_non_empty("Enter file path (.json or .csv): ")
        try:
            saved_path = service.save_to_file(file_path)
        except (OSError, ValueError) as error:
            print(f"Save failed: {error}")
        else:
            print(f"Saved {len(service.patients())} patient(s) to {saved_path}.")

    elif choice == 8:
        file_path = read_non_empty("Enter file path (.json or .csv): ")
        try:
            loaded = service.load_from_file(file_path)
        except (OSError, ValueError) as error:
            print(f"Load failed: {error}")
        else:
            print(f"Loaded {len(loaded)} patient(s) from {file_path}.")

    elif choice == 9:
        print("Goodbye!")
        return False

    else:
        print("Invalid choice. Please select 1-9.")

    return True


def main() -> None:
    """Start the interactive menu loop."""
    service = PatientService()
    while True:
        print_menu()
        choice = read_int("Select an option: ", minimum=1, maximum=9)
        if not handle_choice(service, choice):
            break


if __name__ == "__main__":
    main()
