# 🏥 Hospital Emergency Management System

A Data Structures and Algorithms (DSA) semester project that simulates an emergency-department patient management system. The system registers patients, assigns severity-based priority, manages a waiting queue, supports undo/search operations, and persists records in JSON/CSV formats through both a desktop GUI and a command-line interface.

---

## 📋 Project Information

| Field | Details |
|---|---|
| **Project Title** | Hospital Emergency Management System |
| **Course / Subject** | Data Structures and Algorithms (DSA) |
| **Project Type** | University Semester Project |
| **Repository (GitHub)** | https://github.com/SaadRiaz99/Data-Structure-project |
| **Instructor Name** | _[Add Instructor Name]_ |
| **Department** | Artificial Intelligence and Mathematics |
| **University** | _[Add University Name]_ |

### Team / Contributors

| Name | Role / Contribution |
|---|---|
| Saad Bin Riaz | Core implementation, repository setup, CLI/package setup, integration, documentation |
| Umair Hayat | GUI enhancements, CSV handling, issue fixes |
| Syed Mzahir Ali | GUI/web interface work, UI refresh, feature updates |

---

## 📌 Table of Contents

- [Project Overview](#-project-overview)
- [Objectives](#-objectives)
- [Methodology](#-methodology)
- [System Features](#-system-features)
- [Functional Requirements](#-functional-requirements)
- [Non-Functional Requirements](#-non-functional-requirements)
- [Data Structures & Algorithms Used](#-data-structures--algorithms-used)
- [System Workflow](#-system-workflow)
- [Severity Levels](#-severity-levels)
- [Time Complexity](#-time-complexity)
- [User Interface (UI)](#-user-interface-ui)
- [Technologies Used](#-technologies-used)
- [Project Structure](#-project-structure)
- [How to Run](#-how-to-run)
- [CLI Menu](#-cli-menu)
- [Sample Data](#-sample-data)
- [Testing & Quality](#-testing--quality)
- [Project Tooling](#-project-tooling)
- [Commit History](#-commit-history)
- [Pull Request (PR) Proposal & Workflow](#-pull-request-pr-proposal--workflow)
- [Benefits of the Project](#-benefits-of-the-project)
- [Limitations](#-limitations)
- [Disclaimer](#-disclaimer)

---

## 📖 Project Overview

The **Hospital Emergency Management System** is designed to manage patients in a hospital emergency department. It registers patients, assigns severity levels, prioritizes emergency cases, and maintains a waiting queue. Patients with the most critical conditions are treated first, ensuring emergency handling follows a realistic priority-based workflow.

This project demonstrates practical implementation of core DSA concepts in a real-world scenario:

- **Linked List** for patient record/queue management
- **Stack** for undoing the last registration
- **Quick Sort** for severity-based prioritization
- **Binary Search** for efficient patient lookup by ID
- **File handling (JSON/CSV)** for persistent storage

---

## 🎯 Objectives

- Register patients with unique patient IDs.
- Assign and validate severity levels for each patient.
- Prioritize patients according to medical urgency.
- Call/treat the most critical patient first.
- Maintain a waiting queue for pending patients.
- Undo the last patient registration safely.
- Search for patients efficiently using a unique ID.
- Save and load patient records using **JSON** and **CSV** files.
- Provide both **GUI** and **CLI** interfaces.
- Demonstrate practical use of data structures and algorithms in a real-world use case.

---

## 🧭 Methodology

The project was developed using a modular, incremental approach:

1. **Problem Analysis**
   - Identified emergency-room workflow needs: registration, prioritization, treatment order, search, undo, and record persistence.

2. **Data Structure Selection**
   - Selected Linked List for dynamic patient records, Stack for undo history, Quick Sort for priority ordering, and Binary Search for fast ID lookup.

3. **Modular Design**
   - Separated the system into layers: `models`, `data_structures`, `algorithms`, `services`, `storage`, `gui`, and `main` (CLI) for maintainability.

4. **Implementation**
   - Implemented core DSA components first, then integrated them through `PatientService`.
   - Added file import/export (JSON/CSV) and validation rules.

5. **Interface Development**
   - Built a CLI menu for functional demonstration.
   - Built a Tkinter desktop GUI for a user-friendly visual experience.

6. **Testing & Validation**
   - Added unit tests for models, data structures, algorithms, services, file handling, CLI, GUI, and sample data.
   - Configured GitHub Actions to run tests across supported Python versions.

7. **Documentation & Version Control**
   - Maintained documentation, commit history, and collaborative development through Git/GitHub branches and pull requests.

---

## ⚙️ System Features

### 1. Patient Registration
- Registers new patients with ID, name, age, and severity level.
- Validates input (unique positive ID, non-empty name, valid age/severity range).
- Prevents duplicate patient IDs.

### 2. Emergency Priority System
- Prioritizes patients based on severity.
- Uses **Quick Sort** to arrange patients by urgency.
- Ensures critical patients are handled first.

### 3. Waiting Queue Management
- Maintains a waiting queue of registered patients.
- Displays queue in priority order.
- Calls/removes the highest-priority patient.

### 4. Undo Last Registration
- Reverses the most recent registration using a **Stack**.
- Restores the previous queue state safely.

### 5. Patient Search
- Searches patient records by unique ID.
- Uses **Binary Search** for efficient lookup on sorted ID data.

### 6. File Handling (JSON & CSV)
- Exports patient records to `.json` or `.csv`.
- Imports and validates records from `.json` or `.csv`.
- Rejects malformed records, missing headers, invalid values, and duplicate IDs.
- Supports UTF-8 files (including BOM) and skips blank CSV rows.

### 7. Sample Data Support
- Includes ready-to-use sample datasets:
  - `hospital_emergency/data/sample_patients.csv`
  - `hospital_emergency/data/sample_patients.json`
- Can be loaded from GUI, CLI, or service layer.

### 8. Desktop GUI & CLI
- Modern Tkinter GUI (standard library only).
- Text-based CLI menu for terminal usage.
- Both interfaces use the same core service logic.

---

## ✅ Functional Requirements

| ID | Functional Requirement |
|---|---|
| FR-01 | The system shall allow the user to register a new patient with ID, name, age, and severity. |
| FR-02 | The system shall validate patient data before saving (ID, name, age, severity). |
| FR-03 | The system shall ensure every patient ID is unique (primary key). |
| FR-04 | The system shall store and manage patient records using a linked list. |
| FR-05 | The system shall display all registered patients. |
| FR-06 | The system shall sort/prioritize patients by severity level. |
| FR-07 | The system shall call and remove the most critical patient from the waiting queue. |
| FR-08 | The system shall display the waiting queue in priority order. |
| FR-09 | The system shall allow searching for a patient by ID. |
| FR-10 | The system shall undo the last patient registration. |
| FR-11 | The system shall save patient records to JSON and CSV files. |
| FR-12 | The system shall load patient records from JSON and CSV files with validation. |
| FR-13 | The system shall load bundled sample patient data. |
| FR-14 | The system shall provide a CLI menu for user interaction. |
| FR-15 | The system shall provide a desktop GUI for user interaction. |

---

## 🛡️ Non-Functional Requirements

| ID | Non-Functional Requirement |
|---|---|
| NFR-01 | **Usability:** The system should be easy to operate through clear CLI menus and an intuitive GUI. |
| NFR-02 | **Reliability:** Invalid inputs and malformed files should be handled gracefully without crashing. |
| NFR-03 | **Performance:** Core operations should use efficient DSA approaches (e.g., O(1) stack undo, O(log n) binary search). |
| NFR-04 | **Maintainability:** Code should be modular and separated by responsibility (models, DSA, services, storage, UI). |
| NFR-05 | **Portability:** The project should run on systems with Python 3.9+ (Windows/Linux/macOS). |
| NFR-06 | **Testability:** Core components should be covered by automated unit tests. |
| NFR-07 | **Data Integrity:** Duplicate IDs and invalid records must be rejected during registration and file import. |
| NFR-08 | **Availability of Interfaces:** Users should be able to use either GUI or CLI based on environment. |
| NFR-09 | **No External Runtime Dependency:** The application should run using Python standard library only. |

---

## 🧠 Data Structures & Algorithms Used

| Data Structure / Algorithm | Purpose in Project |
|---|---|
| **Linked List** | Stores patient records and supports dynamic queue management. |
| **Stack** | Implements undo functionality for the last registration. |
| **Quick Sort** | Sorts patients by severity/priority for treatment order. |
| **Binary Search** | Searches patients by unique ID efficiently. |
| **Patient Service Layer** | Coordinates models, DSA logic, and storage operations. |
| **JSON/CSV File Handling** | Persists and restores patient records. |

---

## 🔄 System Workflow

1. Start the application (GUI or CLI).
2. Register a new patient (or load records from JSON/CSV/sample data).
3. Validate patient details and enforce unique patient ID.
4. Store patient record in the linked list / waiting structure.
5. Sort/prioritize patients based on severity (Quick Sort).
6. Call the most critical patient when requested.
7. Search patient by ID (Binary Search) when needed.
8. Undo last registration if required (Stack).
9. Save records to JSON/CSV for future use.
10. Exit the system.

---

## 🚨 Severity Levels

| Severity Level | Priority | Description |
|:---:|---|---|
| 1 | Critical | Life-threatening emergency |
| 2 | High | Serious medical condition |
| 3 | Medium | Requires medical attention |
| 4 | Low | Non-critical condition |

> **Note:** A lower severity number means a **higher** treatment priority.

---

## ⏱️ Time Complexity

| Operation | Data Structure / Algorithm | Average / Expected Time Complexity |
|---|---|---|
| Patient Registration (append/insert) | Linked List | `O(1)`* |
| Undo Last Registration | Stack | `O(1)` |
| Priority Sorting | Quick Sort | `O(n log n)` average |
| Patient Search (by ID) | Binary Search | `O(log n)` |
| Display/Traversal | Linked List | `O(n)` |

\* `O(1)` when inserting at head or when a tail pointer is maintained.

---

## 🖥️ User Interface (UI)

### Desktop GUI (Tkinter)
- Dark, card-based desktop interface built with Python standard library (`tkinter`).
- Animated/stat-based dashboard counters.
- Priority queue and registration-order views.
- Live search (ID-based binary search / name-based filtering).
- Actions: Register, Call Next, Undo, Clear, Load/Save JSON/CSV, Load Sample Data.
- Input feedback (validation cues) and notifications.
- Keyboard shortcuts:
  - `Enter` = Register
  - `F5` = Call Next
  - `Ctrl+Z` = Undo
  - `Ctrl+S` = Save
  - `Ctrl+O` = Open

### CLI (Terminal Menu)
- Text-based menu for core operations.
- Useful for demonstrating DSA logic in a simple environment.
- Supports registration, display, call next, queue view, undo, search, save/load.

---

## 🛠️ Technologies Used

| Item | Details |
|---|---|
| **Programming Language** | Python 3.9+ |
| **GUI Framework** | Tkinter (Python standard library) |
| **Data Structures** | Linked List, Stack |
| **Algorithms** | Quick Sort, Binary Search |
| **Storage Formats** | JSON, CSV |
| **Testing** | `unittest` / `pytest` configuration |
| **CI/CD** | GitHub Actions |
| **Version Control** | Git & GitHub |

---

## 📂 Project Structure

```text
.
├── .github/
│   └── workflows/
│       └── tests.yml                 # CI workflow for automated tests
├── gui/                              # GUI package entry/support
├── hospital_emergency/
│   ├── __init__.py
│   ├── __main__.py                   # Module entry point (GUI by default, --cli supported)
│   ├── main.py                       # CLI menu application
│   ├── gui.py                        # Tkinter desktop GUI
│   ├── algorithms/
│   │   ├── searching.py              # Binary search implementation
│   │   └── sorting.py                # Quick sort implementation
│   ├── data/
│   │   ├── sample_patients.csv       # Sample dataset (CSV)
│   │   └── sample_patients.json      # Sample dataset (JSON)
│   ├── data_structures/
│   │   ├── linked_list.py            # Linked list implementation
│   │   └── stack.py                  # Stack implementation
│   ├── models/
│   │   └── patient.py                # Patient model and validation
│   ├── services/
│   │   └── patient_service.py        # Business logic / workflow coordination
│   └── storage/
│       └── file_handler.py           # JSON/CSV import-export and validation
├── tests/                            # Unit tests
├── .gitignore
├── DSweb.html                        # Web UI page (project asset)
├── Project_Documentation.html        # Local documentation artifact
├── pyproject.toml                    # Package/config metadata
├── Readme.md                         # Project documentation (this file)
└── requirements.txt                  # Runtime dependency note
```

---

## ▶️ How to Run

### Prerequisites
- Python **3.9+** installed
- No third-party runtime dependencies required

### 1. Clone the Repository

```bash
git clone https://github.com/SaadRiaz99/Data-Structure-project.git
cd Data-Structure-project
```

### 2. (Optional) Install the Project

```bash
python -m pip install -e .
```

### 3. Run the Desktop GUI

```bash
python -m hospital_emergency
```

### 4. Run the CLI

```bash
python -m hospital_emergency.main
```

### 5. Run Tests

```bash
python -m unittest discover -s tests -v
```

> GUI tests are skipped automatically on headless machines (e.g., CI environments without display).

---

## 📋 CLI Menu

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
|:---:|---|
| 1 | Register a new patient (ID, name, age, severity) |
| 2 | Display all registered patients |
| 3 | Call and remove the most critical patient |
| 4 | Display waiting queue in priority order |
| 5 | Undo the last registration |
| 6 | Search a patient by ID |
| 7 | Save records to JSON/CSV |
| 8 | Load records from JSON/CSV |
| 9 | Exit application |

---

## 🗂️ Sample Data

The repository includes sample records for quick testing/demo:

- `hospital_emergency/data/sample_patients.csv`
- `hospital_emergency/data/sample_patients.json`

Both files contain the same sample dataset (covering all severity levels). You can load them via:
- GUI: **Sample data** button
- CLI: load option/menu flow (file loading)
- Code: `PatientService().load_sample_data("csv")`

---

## 🧪 Testing & Quality

Automated tests are included for major components:

- `tests/test_data_structures.py`
- `tests/test_patient_service.py`
- `tests/test_file_handler.py`
- `tests/test_main.py`
- `tests/test_gui.py`
- `tests/test_sample_data.py`
- `tests/test_project.py`

GitHub Actions workflow (`.github/workflows/tests.yml`) runs tests on pushes and pull requests (Python 3.9–3.13 matrix as configured).

---

## 🧰 Project Tooling

| File | Purpose |
|---|---|
| `pyproject.toml` | Package metadata, scripts, package discovery, pytest config |
| `requirements.txt` | Notes that no third-party runtime dependency is required |
| `.github/workflows/tests.yml` | CI workflow for automated test execution |
| `.gitignore` | Excludes caches/build artifacts/local generated docs |

---

## 🕘 Commit History

Recent development history (from Git log):

| Commit | Date | Author | Message |
|---|---|---|---|
| `e60804b` | 2026-12-10 | Saad Bin Riaz | chore: ignore local project documentation HTML |
| `a835d5e` | 2026-12-10 | Saad Bin Riaz | Merge remote-tracking branch 'origin/Module-2' into main |
| `e1f1ad1` | 2026-12-08 | Umair Hayat | modifying GUI and adding csv and fix issues |
| `359c752` | 2026-12-08 | Saad Bin Riaz | Merge remote-tracking branch 'origin/main' into main |
| `84f5fbe` | 2026-12-08 | syed muhammad mazahir ali zaidi | style: refresh desktop GUI surfaces |
| `3378de7` | 2026-12-08 | syed muhammad mazahir ali zaidi | revert: undo latest DSweb changes |
| `7d8b296` | 2026-12-08 | Mzahir99 | add some changes |
| `daa8a79` | 2026-12-06 | Saad Bin Riaz | Update contributors section in Readme.md |
| `480020f` | 2026-12-05 | Mzahir99 | feat: add Module 3 web and desktop GUI |
| `b974712` | 2026-12-05 | Mzahir99 | Merge branch 'main' of https://github.com/SaadRiaz99/Data-Structure-project into module-3 |
| `55aaec1` | 2026-12-05 | Saad Bin Riaz | Merge pull request #9 from SaadRiaz99/Module-1 |
| `b0b08bf` | 2026-12-05 | Saad Bin Riaz | ci: pin test runner to ubuntu-24.04 for Python 3.9 |
| `b99687d` | 2026-12-04 | Saad Bin Riaz | Merge pull request #2 from SaadRiaz99/Module-1 |
| `1154ebf` | 2026-12-04 | Saad Bin Riaz | docs: document CLI commands and module launcher usage |
| `680134b` | 2026-12-04 | Saad Bin Riaz | feat: add package entry point for python -m hospital_emergency |
| `264c9ee` | 2026-12-04 | Saad Bin Riaz | feat: add argparse-based CLI for add, list, search, and call |
| `97a961d` | 2026-12-04 | Saad Bin Riaz | fix: preserve duplicate severity levels when ordering waiting queue |
| `bafd3ea` | 2026-12-04 | Saad Bin Riaz | perf: add tail pointer for O(1) append in linked list |
| `be3261c` | 2026-12-04 | Saad Bin Riaz | chore: ignore generated documentation and proposal files |
| `b66b752` | 2026-12-03 | Saad Bin Riaz | Merge remote-tracking branch 'origin/main' into Module-1 |



---

## 🔀 Pull Request (PR) Proposal & Workflow

### PR Proposal (Recommended Template)

**Title:** `docs: improve project documentation and submission details`

**Summary**
- Update README with complete academic/project documentation.
- Add functional and non-functional requirements.
- Add methodology, UI details, benefits, and PR workflow.
- Add commit history and repository/instructor/project metadata sections.

**Proposed Changes**
- Improve formatting and structure of `Readme.md`.
- Add placeholders for official submission details (Instructor/IDs/University).
- Document testing, tooling, and usage instructions clearly.

**Reason / Benefit**
- Makes the project submission-ready and easier to evaluate.
- Improves clarity for instructors and collaborators.
- Provides a professional documentation standard for future enhancements.

### Suggested Git Workflow / PR Methodology

1. Create a feature branch from `main` (e.g., `docs/update-readme`).
2. Make focused documentation changes.
3. Run tests locally (`python -m unittest discover -s tests -v`).
4. Commit with a clear message (e.g., `docs: update project documentation`).
5. Push branch to GitHub and open a Pull Request.
6. Request review from team members.
7. Address feedback, ensure CI passes, then merge into `main`.



---

## 🌟 Benefits of the Project

- **Practical DSA Learning:** Demonstrates real use of linked lists, stacks, sorting, and searching.
- **Better Emergency Prioritization:** Ensures critical patients are handled first.
- **Improved Record Management:** Supports structured patient storage and retrieval.
- **Data Persistence:** Saves and loads records through JSON/CSV files.
- **User-Friendly Access:** Provides both GUI and CLI interfaces.
- **Reduced Manual Errors:** Input validation and duplicate-ID checks improve data integrity.
- **Team Collaboration Ready:** Modular codebase, tests, and GitHub workflow support teamwork.
- **Extensible Design:** Can be enhanced with database support, login roles, or reporting features.

---

## ⚠️ Limitations

- This is an academic simulation, not a production medical system.
- Data is file-based (JSON/CSV), not a centralized database.
- No authentication/role-based access control.
- No real-time multi-user synchronization.

---

## 📜 Disclaimer

This project was developed for educational purposes as part of a university **Data Structures and Algorithms (DSA)** course. It is a simulation of an emergency patient management workflow and is **not intended for actual medical or hospital use**.
