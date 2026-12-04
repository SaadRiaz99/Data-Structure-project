"""Command-line interface for the hospital emergency management system."""

import argparse
import sys
from typing import List, Optional, Sequence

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


def run_interactive_menu() -> None:
    """Start the interactive menu loop."""
    service = PatientService()
    while True:
        print_menu()
        choice = read_int("Select an option: ", minimum=1, maximum=9)
        if not handle_choice(service, choice):
            break


def build_parser() -> argparse.ArgumentParser:
    """Create the command-line argument parser."""
    parser = argparse.ArgumentParser(
        prog="hospital-emergency",
        description="Hospital Emergency Management System (basic CLI).",
    )
    subparsers = parser.add_subparsers(dest="command")

    subparsers.add_parser("interactive", help="Start the interactive menu (default).")
    subparsers.add_parser("gui", help="Start the graphical user interface.")

    add_parser = subparsers.add_parser("add", help="Add a patient to a data file.")
    add_parser.add_argument("--file", required=True, help="Path to .json or .csv file.")
    add_parser.add_argument("--id", type=int, required=True, help="Patient ID.")
    add_parser.add_argument("--name", required=True, help="Patient name.")
    add_parser.add_argument("--age", type=int, required=True, help="Patient age.")
    add_parser.add_argument("--severity", type=int, required=True, help="Severity (1-4).")

    list_parser = subparsers.add_parser("list", help="List patients from a data file.")
    list_parser.add_argument("--file", required=True, help="Path to .json or .csv file.")
    list_parser.add_argument(
        "--sort",
        choices=["registration", "priority"],
        default="registration",
        help="How to display patients.",
    )

    search_parser = subparsers.add_parser("search", help="Search for a patient by ID.")
    search_parser.add_argument("--file", required=True, help="Path to .json or .csv file.")
    search_parser.add_argument("--id", type=int, required=True, help="Patient ID to find.")

    call_parser = subparsers.add_parser(
        "call",
        help="Call the most critical patient and update the data file.",
    )
    call_parser.add_argument("--file", required=True, help="Path to .json or .csv file.")

    return parser


def run_cli_command(args: argparse.Namespace) -> int:
    """Run a non-interactive CLI command."""
    service = PatientService()

    if args.command == "add":
        try:
            try:
                service.load_from_file(args.file)
            except FileNotFoundError:
                # If the file does not exist yet, start with an empty list.
                pass

            if args.id < 1:
                raise ValueError("Patient ID must be at least 1.")
            if not args.name.strip():
                raise ValueError("Patient name cannot be empty.")
            if args.age < 0 or args.age > 120:
                raise ValueError("Age must be between 0 and 120.")
            if args.severity < 1 or args.severity > 4:
                raise ValueError("Severity must be between 1 and 4.")

            patient = Patient(args.id, args.name.strip(), args.age, args.severity)
            service.register(patient)
            service.save_to_file(args.file)
        except (ValueError, OSError) as error:
            print(f"Error: {error}")
            return 1

        print(f"Added patient {patient.name} (ID {patient.patient_id}).")
        print(f"Saved to {args.file}.")
        return 0

    if args.command == "list":
        try:
            service.load_from_file(args.file)
        except (ValueError, OSError) as error:
            print(f"Error: {error}")
            return 1

        patients = service.waiting_queue() if args.sort == "priority" else service.patients()
        title = "Patients (Priority Order)" if args.sort == "priority" else "Patients"
        print_patient_table(patients, title)
        return 0

    if args.command == "search":
        try:
            service.load_from_file(args.file)
        except (ValueError, OSError) as error:
            print(f"Error: {error}")
            return 1

        patient = service.search_by_id(args.id)
        if patient is None:
            print(f"No patient found with ID {args.id}.")
            return 1

        print_patient_table([patient], "Search Result")
        return 0

    if args.command == "call":
        try:
            service.load_from_file(args.file)
            patient = service.call_most_critical()
            if patient is None:
                print("No patients are waiting.")
                return 1
            service.save_to_file(args.file)
        except (ValueError, OSError) as error:
            print(f"Error: {error}")
            return 1

        print(
            f"Calling {patient.name} (ID {patient.patient_id}) "
            f"with {severity_label(patient.severity_level)} priority."
        )
        print(f"Updated file: {args.file}")
        return 0

    print("Unknown command.")
    return 1


def main(argv: Optional[Sequence[str]] = None) -> int:
    """Run the CLI. With no command, start the interactive menu."""
    parser = build_parser()

    if argv is None:
        # Use real CLI args only when they look like our commands.
        # This keeps direct calls like main() working in tests.
        known_commands = {
            "interactive",
            "gui",
            "add",
            "list",
            "search",
            "call",
            "-h",
            "--help",
        }
        cli_args = sys.argv[1:]
        argv = cli_args if (cli_args and cli_args[0] in known_commands) else []

    args = parser.parse_args(argv)

    if args.command == "gui":
        from hospital_emergency.gui import main as gui_main

        return gui_main()

    if args.command in (None, "interactive"):
        run_interactive_menu()
        return 0

    return run_cli_command(args)


if __name__ == "__main__":
    raise SystemExit(main())
