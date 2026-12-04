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

### 8. Graphical Interface (GUI)

- Use a Tkinter desktop window instead of the console menu.
- Register patients with an inline-validated form.
- View the waiting queue with colour-coded severity levels.
- Call, undo, search, save, and load without typing menu numbers.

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
| Patient Registration | Linked List | `O(1)*` |
| Undo Registration | Stack | `O(1)` |
| Priority Sorting | Quick Sort | `O(n log n)` |
| Patient Search | Binary Search | `O(log n)` |

> \*Patient registration is `O(1)` when inserting at the head or when a tail pointer is maintained.

## 🛠️ Technologies Used

| Item | Details |
| :--- | :--- |
| Programming Language | Python |
| Data Structures | Linked List, Stack |
| Algorithms | Quick Sort, Binary Search |
| File Formats | JSON (`json`), CSV (`csv`) |
| GUI Toolkit | Tkinter (`tkinter`, standard library) |
| Development Environment | VS Code / Python-compatible IDE |

## 📁 Project Structure

```text
.
├── .gitignore
├── pyproject.toml
├── requirements.txt
├── Readme.md
├── DOCUMENTATION.md
├── .github/
│   └── workflows/
│       └── tests.yml
├── hospital_emergency/
│   ├── __init__.py
│   ├── __main__.py
│   ├── main.py
│   ├── gui.py
│   ├── gui_validation.py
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
    ├── test_project.py
    ├── test_patient_service.py
    ├── test_file_handler.py
    ├── test_gui_validation.py
    └── test_main.py
```

## 🚀 How to Run

1. Clone or download the repository and open it in a terminal.

2. Optionally install the project so the `hospital-emergency` command is available:

   ```powershell
   python -m pip install -e .
   ```

   There are no third-party runtime dependencies.

3. Start the interactive application:

   ```powershell
   python -m hospital_emergency.main
   ```

   Or:

   ```powershell
   python -m hospital_emergency
   ```

   Or, after installing:

   ```powershell
   hospital-emergency
   ```

4. Start the graphical interface:

   ```powershell
   python -m hospital_emergency.gui
   ```

   Or, after installing:

   ```powershell
   hospital-emergency gui
   ```

5. Run the test suite:

   ```powershell
   python -m unittest discover -s tests -v
   ```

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

## 🖥️ Graphical Interface (GUI)

A Tkinter desktop interface is included for users who prefer working with forms,
tables, and buttons. It uses the same `PatientService` backend as the console menu.

```powershell
python -m hospital_emergency.gui
```

Or, after installing:

```powershell
hospital-emergency gui
```

| GUI Feature | Description |
| :--- | :--- |
| Registration form | Enter ID, name, age, and severity with inline validation. |
| Priority table | Colour-coded rows ordered by severity (1 = critical first). |
| Call / Undo | Call the most critical patient or undo the last registration. |
| Search | Find a patient by ID and highlight the matching row. |
| Save / Load | Choose JSON or CSV files through standard file dialogs. |
| Registration order | Toggle between priority order and registration order. |

**Keyboard shortcuts:** `Ctrl+S` save · `Ctrl+O` load · `F5` refresh · `Ctrl+F` search · `Esc` clear search.

> Tkinter is part of the Python standard library, so no extra dependency is required.

## 💻 Basic CLI Commands

The project also includes a simple command-line mode for quick file-based actions:

```powershell
# Show help
python -m hospital_emergency.main --help

# Add a patient (creates file if it does not exist)
python -m hospital_emergency.main add --file patients.json --id 1 --name "Ali" --age 30 --severity 2

# List patients
python -m hospital_emergency.main list --file patients.json

# List by priority
python -m hospital_emergency.main list --file patients.json --sort priority

# Search by ID
python -m hospital_emergency.main search --file patients.json --id 1

# Call most critical patient (updates file)
python -m hospital_emergency.main call --file patients.json
```

## 🧰 Project Tooling

| File | Purpose |
| :--- | :--- |
| `pyproject.toml` | Package metadata, Python version, console script, and pytest configuration. |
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
