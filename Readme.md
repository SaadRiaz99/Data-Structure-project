# 🏥 Hospital Emergency Management System

## 📌 Project Overview

The **Hospital Emergency Management System** is a Data Structures and Algorithms (DSA) project designed to manage patients in a hospital emergency department.

The system registers patients, assigns severity levels, prioritizes emergency cases, and manages a waiting queue. Patients with the most critical conditions are called first so emergency cases receive immediate attention.

This project demonstrates the practical implementation of:

- **Linked Lists**
- **Stacks**
- **Quick Sort**
- **Binary Search**
- **Patient Service layer**
- **File Handling (JSON & CSV)**

## 🎯 Objectives

- Register patients with unique patient IDs.
- Assign severity levels to registered patients.
- Prioritize patients according to the seriousness of their condition.
- Call the most critical patient first.
- Maintain a waiting queue for patients.
- Undo the last patient registration.
- Search for patients using their unique ID.
- Save and load patient records in **JSON** and **CSV** formats.
- Demonstrate the practical use of data structures and algorithms.

## ⚙️ Main Features

### 1. Patient Registration

- Register new patients.
- Store patient information such as ID, name, age, and severity level.
- Assign a priority level to each patient.

### 2. Emergency Priority System

- Prioritize patients according to their severity level.
- Give priority to the most critical patient.
- Use **Quick Sort** to arrange patients by severity.

### 3. Waiting Queue

- Maintain a list of patients waiting for treatment.
- Manage patients who are waiting to be called.
- Call the highest-priority patient first and remove them from the queue.

### 4. Undo Last Registration

- Undo the most recent patient registration.
- Restore the system to its previous registration state.
- Use a **Stack** to implement undo functionality.

### 5. Patient Search

- Search for a patient using a unique ID.
- Use **Binary Search** to efficiently locate patients in sorted data.

### 6. Patient Service

- Coordinate registration, calling, search, undo, and file persistence in one place.
- Keep the menu layer separate from the data structures and algorithms.

### 7. File Handling (JSON & CSV)

- Export registered patients to `.json` or `.csv` files.
- Import and validate patient records from `.json` or `.csv` files back into the `LinkedList`.
- Reject malformed records, missing headers, out-of-range fields, and duplicate patient IDs.
- Accept CSV/JSON files saved by Excel or Notepad (UTF-8 with a byte order mark) and skip blank CSV rows.

### 8. Primary Key (Patient ID)

- `patient_id` is the primary key: every patient must have one, and it must be a unique positive whole number.
- Duplicate IDs are rejected on registration, in loaded files, and when merging a file into existing patients (a merge with a clash changes nothing).
- The `Patient` model itself rejects invalid IDs, empty names, ages outside 0–120, and severities outside 1–4.
- `PatientService.exists(id)` and `next_available_id()` support key checks; the GUI shows a live "available / already exists" message while you type.

### 9. Sample Data

- `hospital_emergency/data/sample_patients.csv` and `sample_patients.json` contain the same 30 realistic patient records covering all four severity levels.
- Load them from the GUI (**Sample data** button), from code with `PatientService().load_sample_data("csv")`, or with menu option 8 in the CLI.

### 10. Modern Desktop GUI

- Dark, card-based Tkinter interface (standard library only, no extra installs).
- Animated statistic counters, hover and focus transitions, a fade-in window, slide-in notifications, a highlight flash on newly registered rows, a shake on invalid input, and a pulsing indicator for the next critical patient.
- Priority-queue and registration-order views, live search (numeric input uses binary search on the ID; text searches names), discharge, undo, clear, and JSON/CSV open/save dialogs.
- Shortcuts: `Enter` register, `F5` call next, `Ctrl+Z` undo, `Ctrl+S` save, `Ctrl+O` open.

## 🧠 Data Structures and Algorithms

| Data Structure / Algorithm | Purpose |
| :--- | :--- |
| Linked List | Manage and store patient records and the waiting queue |
| Stack | Undo the last patient registration |
| Quick Sort | Sort patients according to severity level |
| Binary Search | Search for patients using their unique ID |
| Patient Service | Coordinate the workflow between models, data structures, algorithms, and storage |
| File Handler (JSON / CSV) | Persist and restore patient records using JSON and CSV files |

## 🔄 System Workflow

1. Start the Hospital Emergency Management System.
2. Register a patient with personal information and a severity level (or load existing records from a JSON/CSV file).
3. Add the patient to the waiting queue.
4. Sort patients by emergency severity using **Quick Sort**.
5. Call the most critical patient first and remove them from the waiting queue.
6. Search for a patient using **Binary Search**.
7. Undo the last registration if required.
8. Save patient records to a JSON or CSV file.
9. Continue managing patients until the system is closed.

## 📊 Severity Levels

The system uses the following severity levels to determine patient priority:

| Severity Level | Priority | Description |
| :---: | :--- | :--- |
| 1 | Critical | Life-threatening emergency |
| 2 | High | Serious medical condition |
| 3 | Medium | Requires medical attention |
| 4 | Low | Non-critical condition |

> **Note:** A lower severity number represents a higher priority.

## ⏱️ Time Complexity

| Operation | Algorithm | Average / Expected Time Complexity |
| :--- | :--- | :--- |
| Patient Registration | Linked List (tail pointer) | `O(1)`* |
| Undo Registration | Stack | `O(1)` |
| Priority Sorting | Quick Sort | `O(n log n)` |
| Patient Search | Binary Search | `O(log n)` |

> \*The linked list keeps a tail pointer, so appending is `O(1)`. The duplicate-ID check before registration uses Quick Sort + Binary Search, `O(n log n)` overall.

## 🛠️ Technologies Used

| Item | Details |
| :--- | :--- |
| Programming Language | Python |
| Data Structures | Linked List, Stack |
| Algorithms | Quick Sort, Binary Search |
| File Formats | JSON (`json`), CSV (`csv`) |
| User Interface | Tkinter desktop GUI and a text menu (CLI) |
| Development Environment | VS Code / Python-compatible IDE |

## 📁 Project Structure

```text
.
├── .gitignore
├── pyproject.toml
├── requirements.txt
├── .github/
│   └── workflows/
│       └── tests.yml
├── hospital_emergency/
│   ├── __init__.py
│   ├── __main__.py        # python -m hospital_emergency (GUI, or --cli)
│   ├── main.py            # text menu (CLI)
│   ├── gui.py             # modern animated Tkinter GUI
│   ├── data/
│   │   ├── sample_patients.csv
│   │   └── sample_patients.json
│   ├── models/
│   │   ├── __init__.py
│   │   └── patient.py
│   ├── data_structures/
│   │   ├── __init__.py
│   │   ├── linked_list.py
│   │   └── stack.py
│   ├── algorithms/
│   │   ├── __init__.py
│   │   ├── sorting.py
│   │   └── searching.py
│   ├── services/
│   │   ├── __init__.py
│   │   └── patient_service.py
│   └── storage/
│       ├── __init__.py
│       └── file_handler.py
└── tests/
    ├── fixtures/                # invalid files: duplicate / missing primary key, Excel BOM
    ├── test_project.py
    ├── test_data_structures.py
    ├── test_patient_service.py
    ├── test_file_handler.py
    ├── test_sample_data.py
    ├── test_gui.py
    └── test_main.py
```

## 🚀 How to Run

1. Clone or download the repository and open it in a terminal.

2. Optionally install the project so the `hospital-emergency` command is available:

   ```powershell
   python -m pip install -e .
   ```

   There are no third-party runtime dependencies.

3. Start the desktop GUI:

   ```powershell
   python -m hospital_emergency
   ```

   Or start the text menu (CLI):

   ```powershell
   python -m hospital_emergency.main
   ```

   After installing, the commands `hospital-emergency-gui` and `hospital-emergency` are also available.

4. Run the test suite:

   ```powershell
   python -m unittest discover -s tests -v
   ```

   GUI tests are skipped automatically on machines without a display (such as headless CI).

## 📋 Main Menu

```text
1. Register New Patient
2. Display All Patients
3. Call Most Critical Patient
4. Display Waiting Queue
5. Undo Last Registration
6. Search Patient by ID
7. Save Patients to File (JSON / CSV)
8. Load Patients from File (JSON / CSV)
9. Exit
```

| Option | Action |
| :---: | :--- |
| 1 | Prompts for ID, name, age, and severity, then registers the patient. Duplicate IDs are rejected. |
| 2 | Shows all registered patients in registration order. |
| 3 | Calls and removes the most critical patient from the waiting queue. |
| 4 | Shows the waiting queue in priority order. |
| 5 | Undoes the most recent registration that is still waiting. |
| 6 | Finds a patient by ID using binary search. |
| 7 | Saves all current patients to a `.json` or `.csv` file. |
| 8 | Loads patients from a `.json` or `.csv` file into the waiting list. |
| 9 | Exits the application. |

## 🧰 Project Tooling

| File | Purpose |
| :--- | :--- |
| `pyproject.toml` | Package metadata, Python version, console and GUI scripts, bundled sample data, and pytest configuration. |
| `requirements.txt` | Documents that the project needs only the Python standard library. |
| `.github/workflows/tests.yml` | Runs the unit tests on Python 3.9 through 3.13 for pushes and pull requests. |
| `.gitignore` | Keeps bytecode caches, build output, and virtual-environment artifacts out of Git. |

## 🎓 Academic Information

| Field | Details |
| :--- | :--- |
| Project Title | Hospital Emergency Management System |
| Subject | Data Structures and Algorithms (DSA) |
| Project Type | University Semester Project |
| Purpose | Demonstrate practical data structure and algorithm implementations through a real-world emergency management scenario |

## 👨‍💻 Contributors

| Field | Details |
| :--- | :--- |
| Student Name | Saad Bin Riaz , Umair Hayat|
| Student ID | `[Your ID]` |
| Department | Artificial Intelligence and Mathematics |
| University | `` |

## 📜 Disclaimer

This project was developed for educational purposes as part of a university Data Structures and Algorithms course. It is a simulation of an emergency patient management system and is not intended for actual medical or hospital use.
